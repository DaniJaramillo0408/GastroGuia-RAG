import base64
import io
import os
from datetime import datetime, timezone
from bson import ObjectId
from PIL import Image
from common import db, modelo_texto, modelo_imagen, modelo_clip_texto, MODELO_TEXTO, MODELO_IMAGEN


def a_json(v):
    if isinstance(v, ObjectId):
        return str(v)
    if isinstance(v, datetime):
        return v.isoformat()
    if isinstance(v, list):
        return [a_json(x) for x in v]
    if isinstance(v, dict):
        return {k: a_json(x) for k, x in v.items()}
    return v


def condiciones(idioma, desde, hasta):
    c = []
    if idioma:
        c.append({"idioma": idioma})
    if desde:
        c.append({"fecha": {"$gte": desde}})
    if hasta:
        c.append({"fecha": {"$lte": hasta}})
    return c


def buscar_chunks(pregunta, k=5, idioma=None, fecha_desde=None, fecha_hasta=None, estrategia=None):
    vector = modelo_texto().encode(pregunta).tolist()
    filtro = condiciones(idioma, fecha_desde, fecha_hasta)
    if estrategia:
        filtro.append({"estrategia_chunking": estrategia})
    etapa = {"index": "vector_index", "path": "embedding", "queryVector": vector,
             "numCandidates": max(100, k * 20), "limit": k}
    if filtro:
        etapa["filter"] = {"$and": filtro}
    pipeline = [
        {"$vectorSearch": etapa},
        {"$project": {"doc_id": 1, "chunk_index": 1, "estrategia_chunking": 1, "chunk_texto": 1,
                      "idioma": 1, "fecha": 1, "score": {"$meta": "vectorSearchScore"}}},
    ]
    return list(db.chunks.aggregate(pipeline))


def buscar_texto(pregunta, k=5, idioma=None, fecha_desde=None, fecha_hasta=None):
    filtro = {"$text": {"$search": pregunta}}
    if idioma:
        filtro["idioma"] = idioma
    rango = {}
    if fecha_desde:
        rango["$gte"] = fecha_desde
    if fecha_hasta:
        rango["$lte"] = fecha_hasta
    if rango:
        filtro["fecha"] = rango
    proy = {"score": {"$meta": "textScore"}, "titulo": 1, "idioma": 1, "fecha": 1, "contenido_texto": 1}
    return list(db.documentos.find(filtro, proy).sort([("score", {"$meta": "textScore"})]).limit(k))


def vector_consulta_imagen(texto=None, imagen_b64=None):
    if imagen_b64:
        img = Image.open(io.BytesIO(base64.b64decode(imagen_b64))).convert("RGB")
        return modelo_imagen().encode(img).tolist()
    return modelo_clip_texto().encode(texto).tolist()


def buscar_imagenes(k=5, texto=None, imagen_b64=None):
    vector = vector_consulta_imagen(texto, imagen_b64)
    pipeline = [
        {"$vectorSearch": {"index": "vector_index_img", "path": "embedding", "queryVector": vector,
                           "numCandidates": max(50, k * 10), "limit": k}},
        {"$addFields": {"score": {"$meta": "vectorSearchScore"}}},
        {"$lookup": {"from": "documentos", "localField": "doc_id", "foreignField": "_id", "as": "documento"}},
        {"$unwind": "$documento"},
        {"$project": {"ruta_archivo": 1, "descripcion": 1, "etiquetas": 1, "doc_id": 1, "score": 1,
                      "documento.titulo": 1, "documento.idioma": 1}},
    ]
    return list(db.imagenes.aggregate(pipeline))


def resolver_usuario(user_id=None):
    if user_id:
        if not ObjectId.is_valid(user_id):
            raise ValueError("user_id invalido")
        return ObjectId(user_id)
    u = db.usuarios.find_one({"correo": "usuario.prueba@example.com"}, {"_id": 1})
    if not u:
        raise ValueError("No hay usuario de prueba. Ejecuta python -m scripts.init")
    return u["_id"]


def registrar_consulta(user_id, pregunta, tipo, k, resultados, estrategia=None, modelo=None,
                       filtros=None, respuesta=None):
    ahora = datetime.now(timezone.utc)
    detalle = [{"ref_id": r["_id"], "doc_id": r.get("doc_id", r["_id"]), "score": float(r["score"]),
                "posicion": i + 1} for i, r in enumerate(resultados)]
    reg = {"user_id": user_id, "pregunta": pregunta, "fecha": ahora, "tipo_busqueda": tipo,
           "k": int(k), "estrategia_chunking": estrategia, "modelo": modelo,
           "filtros": {c: v for c, v in (filtros or {}).items() if v is not None},
           "resultados": detalle}
    if respuesta:
        reg["respuesta_generada"] = respuesta
    db.consultas.insert_one(reg)
    db.usuarios.update_one(
        {"_id": user_id},
        {"$push": {"historial_consultas": {"$each": [{"consulta": pregunta, "fecha": ahora}], "$slice": -20}}})


def generar_respuesta(pregunta, chunks):
    from groq import Groq
    contexto = "\n\n".join(f"[{i + 1}] {c['chunk_texto']}" for i, c in enumerate(chunks))
    mensajes = [
        {"role": "system", "content": "Eres el asistente de un restaurante. Responde solo con la informacion del "
                                      "contexto. Si el contexto no contiene la respuesta, di exactamente: "
                                      "'No hay informacion suficiente en la base de conocimiento.' "
                                      "Responde en el idioma de la pregunta y de forma breve."},
        {"role": "user", "content": f"Contexto:\n{contexto}\n\nPregunta: {pregunta}"},
    ]
    cliente = Groq(api_key=os.getenv("GROQ_API_KEY"))
    r = cliente.chat.completions.create(model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
                                        messages=mensajes, temperature=0.2)
    return r.choices[0].message.content


MODELOS = {"semantica": MODELO_TEXTO, "rag": MODELO_TEXTO, "imagen": MODELO_IMAGEN, "texto": None}
