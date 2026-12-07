import json
import os
import time
from pymongo import ASCENDING, DESCENDING, TEXT
from pymongo.errors import OperationFailure
from pymongo.operations import SearchIndexModel
from common import db
from scripts.validators import DIM_TEXTO, DIM_IMAGEN

INDICES_VECTORIALES = {
    "vector_index": {
        "coleccion": "chunks",
        "definicion": {"fields": [
            {"type": "vector", "path": "embedding", "numDimensions": DIM_TEXTO, "similarity": "cosine"},
            {"type": "filter", "path": "idioma"},
            {"type": "filter", "path": "fecha"},
            {"type": "filter", "path": "estrategia_chunking"},
        ]},
    },
    "vector_index_img": {
        "coleccion": "imagenes",
        "definicion": {"fields": [
            {"type": "vector", "path": "embedding", "numDimensions": DIM_IMAGEN, "similarity": "cosine"},
        ]},
    },
}


def crear_indice(col, claves, **opciones):
    try:
        db[col].create_index(claves, **opciones)
    except OperationFailure:
        db[col].drop_index(opciones["name"])
        db[col].create_index(claves, **opciones)
    print("Indice listo:", col, opciones["name"])


def indices_normales():
    crear_indice("documentos", [("fecha", ASCENDING), ("idioma", ASCENDING)], name="idx_fecha_idioma")
    crear_indice("documentos", [("contenido_texto", TEXT)], name="idx_texto",
                 default_language="spanish", language_override="idioma")
    crear_indice("chunks", [("doc_id", ASCENDING), ("estrategia_chunking", ASCENDING)], name="idx_doc_estrategia")
    crear_indice("imagenes", [("doc_id", ASCENDING)], name="idx_imagen_doc")
    crear_indice("consultas", [("user_id", ASCENDING), ("fecha", DESCENDING)], name="idx_usuario_fecha")


def indice_vectorial(nombre, cfg):
    col = db[cfg["coleccion"]]
    existentes = {i["name"]: i for i in col.list_search_indexes()}
    if nombre in existentes:
        col.update_search_index(nombre, cfg["definicion"])
        print("Indice vectorial actualizado:", nombre)
    else:
        col.create_search_index(SearchIndexModel(definition=cfg["definicion"], name=nombre, type="vectorSearch"))
        print("Indice vectorial creado:", nombre)


def esperar_listos(maximo=300):
    inicio = time.time()
    while time.time() - inicio < maximo:
        estados = {}
        for nombre, cfg in INDICES_VECTORIALES.items():
            info = list(db[cfg["coleccion"]].list_search_indexes(nombre))
            estados[nombre] = info[0].get("status") if info else "NO EXISTE"
        print("Estado:", estados)
        if all(e == "READY" for e in estados.values()):
            return True
        time.sleep(15)
    print("Los indices aun no estan READY; revisa Atlas > Search & Vector Search")
    return False


def exportar():
    os.makedirs("esquemas", exist_ok=True)
    salida = {n: {"coleccion": c["coleccion"], "type": "vectorSearch", "definition": c["definicion"]}
              for n, c in INDICES_VECTORIALES.items()}
    with open("esquemas/indices_vectoriales.json", "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)
    print("Definiciones exportadas a esquemas/indices_vectoriales.json")


def main():
    indices_normales()
    for nombre, cfg in INDICES_VECTORIALES.items():
        indice_vectorial(nombre, cfg)
    exportar()
    esperar_listos()


if __name__ == "__main__":
    main()
