import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(override=True)

client = MongoClient(os.getenv("MONGO_URI"))
db = client[os.getenv("DB_NAME", "GastroGuiaRAG")]

MODELO_TEXTO = os.getenv("MODELO_TEXTO", "paraphrase-multilingual-MiniLM-L12-v2")
MODELO_IMAGEN = os.getenv("MODELO_IMAGEN", "clip-ViT-B-32")
MODELO_CLIP_TEXTO = os.getenv("MODELO_CLIP_TEXTO", "sentence-transformers/clip-ViT-B-32-multilingual-v1")

_modelos = {}


def _cargar(clave, nombre):
    if clave not in _modelos:
        from sentence_transformers import SentenceTransformer
        _modelos[clave] = SentenceTransformer(nombre)
    return _modelos[clave]


def modelo_texto():
    return _cargar("texto", MODELO_TEXTO)


def modelo_imagen():
    return _cargar("imagen", MODELO_IMAGEN)


def modelo_clip_texto():
    return _cargar("clip_texto", MODELO_CLIP_TEXTO)


def contar_tokens(texto):
    return len(modelo_texto().tokenizer.tokenize(texto))
