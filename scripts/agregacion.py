from pprint import pprint
from common import db


def mostrar(titulo, coleccion, pipeline):
    print("\n==", titulo)
    for fila in db[coleccion].aggregate(pipeline):
        pprint(fila)


def main():
    mostrar("Documentos en espanol por categoria", "documentos", [
        {"$match": {"idioma": "es"}},
        {"$group": {"_id": "$metadatos.categoria", "total": {"$sum": 1}}},
        {"$project": {"_id": 0, "categoria": "$_id", "total": 1}},
        {"$sort": {"total": -1}},
    ])
    mostrar("Imagenes con su documento asociado", "imagenes", [
        {"$lookup": {"from": "documentos", "localField": "doc_id", "foreignField": "_id", "as": "documento"}},
        {"$unwind": "$documento"},
        {"$project": {"_id": 0, "ruta_archivo": 1, "titulo": "$documento.titulo"}},
        {"$limit": 5},
    ])
    mostrar("Documentos con sus imagenes (referencia desde imagenes.doc_id)", "documentos", [
        {"$match": {"metadatos.tipo": "descripcion", "idioma": "es"}},
        {"$lookup": {"from": "imagenes", "localField": "_id", "foreignField": "doc_id", "as": "fotos"}},
        {"$project": {"_id": 0, "titulo": 1, "total_imagenes": {"$size": "$fotos"},
                      "rutas": "$fotos.ruta_archivo"}},
        {"$limit": 5},
    ])
    mostrar("Chunks por estrategia (cantidad y longitud media)", "chunks", [
        {"$group": {"_id": "$estrategia_chunking", "chunks": {"$sum": 1},
                    "tokens_media": {"$avg": "$num_tokens"}, "tokens_max": {"$max": "$num_tokens"}}},
        {"$project": {"_id": 0, "estrategia": "$_id", "chunks": 1, "tokens_max": 1,
                      "tokens_media": {"$round": ["$tokens_media", 1]}}},
        {"$sort": {"estrategia": 1}},
    ])


if __name__ == "__main__":
    main()
