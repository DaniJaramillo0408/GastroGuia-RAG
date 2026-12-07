import os
import re
import numpy as np
from common import MODELO_TEXTO, modelo_texto, contar_tokens

FIXED_SIZE = int(os.getenv("FIXED_SIZE", 120))
FIXED_OVERLAP = int(os.getenv("FIXED_OVERLAP", 16))
SENT_MAX = int(os.getenv("SENT_MAX", 5))
SENT_OVERLAP = int(os.getenv("SENT_OVERLAP", 1))
SEMANTIC_UMBRAL = float(os.getenv("SEMANTIC_UMBRAL", 0.80))
MAX_TOKENS = int(os.getenv("MAX_TOKENS_CHUNK", 120))

_splitter = {}


def oraciones(texto, idioma):
    try:
        import nltk
        leng = "spanish" if idioma == "es" else "english"
        partes = nltk.sent_tokenize(texto, language=leng)
    except LookupError:
        partes = re.split(r"(?<=[.!?])\s+", texto)
    return [o.strip() for o in partes if o.strip()]


def fixed_size(texto):
    if "s" not in _splitter:
        from langchain_text_splitters import SentenceTransformersTokenTextSplitter
        _splitter["s"] = SentenceTransformersTokenTextSplitter(
            model_name=MODELO_TEXTO, tokens_per_chunk=FIXED_SIZE, chunk_overlap=FIXED_OVERLAP)
    return [c.strip() for c in _splitter["s"].split_text(texto) if c.strip()]


def _ventanas(o, puede_unir, max_oraciones, overlap):
    chunks = []
    i = 0
    while i < len(o):
        fin = i + 1
        while fin < len(o) and fin - i < max_oraciones and puede_unir(i, fin):
            fin += 1
        chunks.append(" ".join(o[i:fin]))
        if fin >= len(o):
            break
        i = max(i + 1, fin - overlap)
    return chunks


def sentence_aware(texto, idioma, max_oraciones=None, overlap=None):
    max_oraciones = max_oraciones or SENT_MAX
    overlap = SENT_OVERLAP if overlap is None else overlap
    o = oraciones(texto, idioma)
    tok = [contar_tokens(x) for x in o]
    return _ventanas(o, lambda i, fin: sum(tok[i:fin + 1]) <= MAX_TOKENS, max_oraciones, overlap)


def semantic(texto, idioma, umbral=None, max_oraciones=8):
    umbral = SEMANTIC_UMBRAL if umbral is None else umbral
    o = oraciones(texto, idioma)
    if len(o) <= 1:
        return o
    emb = modelo_texto().encode(o, normalize_embeddings=True)
    tok = [contar_tokens(x) for x in o]

    def puede_unir(i, fin):
        centro = emb[i:fin].mean(axis=0)
        centro = centro / np.linalg.norm(centro)
        return float(emb[fin] @ centro) >= umbral and sum(tok[i:fin + 1]) <= MAX_TOKENS

    return _ventanas(o, puede_unir, max_oraciones, 0)
