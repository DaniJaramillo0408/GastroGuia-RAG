import os
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Literal, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from common import db, modelo_texto, modelo_imagen, modelo_clip_texto
from app import servicios as s

ESTRATEGIA = os.getenv("ESTRATEGIA_POR_DEFECTO", "sentence-aware")


@asynccontextmanager
async def lifespan(app):
    modelo_texto()
    modelo_imagen()
    modelo_clip_texto()
    yield


app = FastAPI(title="GastroGuia RAG", lifespan=lifespan)


class Busqueda(BaseModel):
    pregunta: str = ""
    tipo: Literal["vectorial", "texto", "imagen"] = "vectorial"
    k: int = 5
    idioma: Optional[Literal["es", "en"]] = None
    fecha_desde: Optional[datetime] = None
    fecha_hasta: Optional[datetime] = None
    estrategia: Optional[Literal["fixed-size", "sentence-aware", "semantic"]] = None
    imagen_base64: Optional[str] = None
    user_id: Optional[str] = None


class Rag(BaseModel):
    pregunta: str
    k: int = 3
    idioma: Optional[Literal["es", "en"]] = None
    fecha_desde: Optional[datetime] = None
    fecha_hasta: Optional[datetime] = None
    estrategia: Optional[Literal["fixed-size", "sentence-aware", "semantic"]] = None
    user_id: Optional[str] = None


def usuario(user_id):
    try:
        return s.resolver_usuario(user_id)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/search")
def buscar(b: Busqueda):
    uid = usuario(b.user_id)
    if not b.pregunta and not (b.tipo == "imagen" and b.imagen_base64):
        raise HTTPException(400, "Falta la pregunta (o imagen_base64 para buscar por imagen)")
    filtros = {"idioma": b.idioma, "fecha_desde": b.fecha_desde, "fecha_hasta": b.fecha_hasta}
    estrategia = None
    if b.tipo == "vectorial":
        estrategia = b.estrategia or ESTRATEGIA
        res = s.buscar_chunks(b.pregunta, b.k, b.idioma, b.fecha_desde, b.fecha_hasta, estrategia)
        tipo = "semantica"
    elif b.tipo == "texto":
        res = s.buscar_texto(b.pregunta, b.k, b.idioma, b.fecha_desde, b.fecha_hasta)
        tipo = "texto"
    else:
        res = s.buscar_imagenes(b.k, texto=b.pregunta, imagen_b64=b.imagen_base64)
        tipo = "imagen"
        filtros = {}
    s.registrar_consulta(uid, b.pregunta or "(busqueda con imagen de referencia)", tipo, b.k, res, estrategia, s.MODELOS[tipo], filtros)
    return {"tipo": b.tipo, "total": len(res), "resultados": s.a_json(res)}


@app.post("/rag")
def rag(b: Rag):
    uid = usuario(b.user_id)
    estrategia = b.estrategia or ESTRATEGIA
    chunks = s.buscar_chunks(b.pregunta, b.k, b.idioma, b.fecha_desde, b.fecha_hasta, estrategia)
    if not chunks:
        raise HTTPException(404, "No se recuperaron fragmentos para esa consulta")
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(500, "Falta GROQ_API_KEY en el .env")
    respuesta = s.generar_respuesta(b.pregunta, chunks)
    filtros = {"idioma": b.idioma, "fecha_desde": b.fecha_desde, "fecha_hasta": b.fecha_hasta}
    s.registrar_consulta(uid, b.pregunta, "rag", b.k, chunks, estrategia, s.MODELOS["rag"], filtros, respuesta)
    return {"respuesta": respuesta, "contexto": s.a_json(chunks)}


@app.get("/users/{user_id}/history")
def historial(user_id: str, limite: int = 10):
    uid = usuario(user_id)
    u = db.usuarios.find_one({"_id": uid}, {"nombre": 1, "historial_consultas": 1})
    if not u:
        raise HTTPException(404, "Usuario no encontrado")
    consultas = list(db.consultas.find({"user_id": uid}).sort("fecha", -1).limit(limite))
    return s.a_json({"usuario": u["nombre"], "historial_embebido": u["historial_consultas"][-limite:],
                     "consultas": consultas})

from fastapi import UploadFile, File
import base64


@app.post("/search/imagen")
async def buscar_por_imagen(archivo: UploadFile = File(...), k: int = 3, user_id: Optional[str] = None):
    uid = usuario(user_id)
    contenido = await archivo.read()
    res = s.buscar_imagenes(k, imagen_b64=base64.b64encode(contenido).decode())
    s.registrar_consulta(uid, f"(imagen de referencia: {archivo.filename})", "imagen", k, res,
                         None, s.MODELOS["imagen"], {})
    return {"tipo": "imagen", "total": len(res), "resultados": s.a_json(res)}
