import json
import os
from common import db

DIM_TEXTO = 384
DIM_IMAGEN = 512


def esquema(requeridos, props):
    return {"$jsonSchema": {"bsonType": "object", "required": requeridos, "properties": props}}


def vector(n):
    return {"bsonType": "array", "minItems": n, "maxItems": n, "items": {"bsonType": "double"}}


VALIDADORES = {
    "documentos": esquema(
        ["titulo", "idioma", "fecha", "fuente", "contenido_texto", "metadatos"],
        {
            "titulo": {"bsonType": "string", "minLength": 1},
            "idioma": {"enum": ["es", "en"]},
            "fecha": {"bsonType": "date"},
            "fuente": {"bsonType": "string", "minLength": 1},
            "contenido_texto": {"bsonType": "string", "minLength": 1},
            "metadatos": {
                "bsonType": "object",
                "required": ["autor", "categoria", "etiquetas"],
                "properties": {
                    "autor": {"bsonType": "string"},
                    "categoria": {"bsonType": "string"},
                    "etiquetas": {"bsonType": "array", "items": {"bsonType": "string"}},
                },
            },
        },
    ),
    "chunks": esquema(
        ["doc_id", "chunk_index", "estrategia_chunking", "chunk_texto", "embedding", "modelo",
         "idioma", "fecha", "num_tokens"],
        {
            "doc_id": {"bsonType": "objectId"},
            "chunk_index": {"bsonType": "int", "minimum": 0},
            "estrategia_chunking": {"enum": ["fixed-size", "sentence-aware", "semantic"]},
            "chunk_texto": {"bsonType": "string", "minLength": 1},
            "embedding": vector(DIM_TEXTO),
            "modelo": {"bsonType": "string"},
            "idioma": {"enum": ["es", "en"]},
            "fecha": {"bsonType": "date"},
            "fecha_ingesta": {"bsonType": "date"},
            "num_tokens": {"bsonType": "int", "minimum": 1},
        },
    ),
    "imagenes": esquema(
        ["doc_id", "ruta_archivo", "descripcion", "etiquetas", "embedding", "modelo"],
        {
            "doc_id": {"bsonType": "objectId"},
            "ruta_archivo": {"bsonType": "string", "minLength": 1},
            "descripcion": {"bsonType": "string", "minLength": 1},
            "etiquetas": {"bsonType": "array", "items": {"bsonType": "string"}},
            "embedding": vector(DIM_IMAGEN),
            "modelo": {"bsonType": "string"},
        },
    ),
    "usuarios": esquema(
        ["nombre", "correo", "activo", "historial_consultas"],
        {
            "nombre": {"bsonType": "string", "minLength": 1},
            "correo": {"bsonType": "string", "pattern": "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$"},
            "activo": {"bsonType": "bool"},
            "historial_consultas": {
                "bsonType": "array",
                "maxItems": 20,
                "items": {
                    "bsonType": "object",
                    "required": ["consulta", "fecha"],
                    "properties": {"consulta": {"bsonType": "string"}, "fecha": {"bsonType": "date"}},
                },
            },
        },
    ),
    "consultas": esquema(
        ["user_id", "pregunta", "fecha", "tipo_busqueda", "k", "resultados"],
        {
            "user_id": {"bsonType": "objectId"},
            "pregunta": {"bsonType": "string", "minLength": 1},
            "fecha": {"bsonType": "date"},
            "tipo_busqueda": {"enum": ["semantica", "texto", "imagen", "rag"]},
            "k": {"bsonType": "int", "minimum": 1},
            "estrategia_chunking": {"enum": ["fixed-size", "sentence-aware", "semantic", None]},
            "modelo": {"bsonType": ["string", "null"]},
            "filtros": {"bsonType": "object"},
            "resultados": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "required": ["ref_id", "doc_id", "score", "posicion"],
                    "properties": {
                        "ref_id": {"bsonType": "objectId"},
                        "doc_id": {"bsonType": "objectId"},
                        "score": {"bsonType": "double"},
                        "posicion": {"bsonType": "int", "minimum": 1},
                    },
                },
            },
            "respuesta_generada": {"bsonType": "string"},
        },
    ),
}


def exportar():
    os.makedirs("esquemas", exist_ok=True)
    with open("esquemas/validadores.json", "w", encoding="utf-8") as f:
        json.dump(VALIDADORES, f, ensure_ascii=False, indent=2)
    print("Validadores exportados a esquemas/validadores.json")


def aplicar():
    existentes = db.list_collection_names()
    for nombre, validador in VALIDADORES.items():
        if nombre in existentes:
            db.command("collMod", nombre, validator=validador,
                       validationLevel="strict", validationAction="error")
            print("Validador actualizado:", nombre)
        else:
            db.create_collection(nombre, validator=validador,
                                 validationLevel="strict", validationAction="error")
            print("Coleccion creada con validador:", nombre)
    exportar()


if __name__ == "__main__":
    aplicar()
