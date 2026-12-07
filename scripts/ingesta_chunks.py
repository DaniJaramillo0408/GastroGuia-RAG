import json
import os
import sys
import time
from datetime import datetime, timezone
from common import db, modelo_texto, contar_tokens, MODELO_TEXTO
import chunking

ESTRATEGIAS = ["fixed-size", "sentence-aware", "semantic"]
LIMITE_MODELO = 128


def trocear(estrategia, texto, idioma):
    if estrategia == "fixed-size":
        return chunking.fixed_size(texto)
    if estrategia == "sentence-aware":
        return chunking.sentence_aware(texto, idioma)
    return chunking.semantic(texto, idioma)


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todas"
    lista = ESTRATEGIAS if arg == "todas" else [arg]
    docs = list(db.documentos.find({}, {"idioma": 1, "fecha": 1, "contenido_texto": 1}))
    modelo_texto()
    ruta = "resultados/tiempos_chunking.json"
    os.makedirs("resultados", exist_ok=True)
    tiempos = json.load(open(ruta)) if os.path.exists(ruta) else {}
    for est in lista:
        db.chunks.delete_many({"estrategia_chunking": est})
        inicio = time.time()
        partes_por_doc = [trocear(est, d["contenido_texto"], d["idioma"]) for d in docs]
        t_frag = time.time() - inicio
        lote, truncados = [], 0
        inicio = time.time()
        for d, partes in zip(docs, partes_por_doc):
            vectores = modelo_texto().encode(partes, batch_size=32).tolist()
            ahora = datetime.now(timezone.utc)
            for i, (t, v) in enumerate(zip(partes, vectores)):
                n = contar_tokens(t)
                truncados += n + 2 > LIMITE_MODELO
                lote.append({
                    "doc_id": d["_id"], "chunk_index": i, "estrategia_chunking": est,
                    "chunk_texto": t, "embedding": v, "modelo": MODELO_TEXTO,
                    "idioma": d["idioma"], "fecha": d["fecha"], "fecha_ingesta": ahora, "num_tokens": n,
                })
        t_emb = time.time() - inicio
        if lote:
            db.chunks.insert_many(lote)
        tiempos[est] = {"fragmentacion_s": round(t_frag, 2), "embeddings_s": round(t_emb, 2),
                        "chunks": len(lote), "truncados": truncados}
        print(f"{est}: {len(lote)} chunks | fragmentar {t_frag:.2f} s | embeddings {t_emb:.2f} s | "
              f"chunks que exceden {LIMITE_MODELO} tokens: {truncados}")
    with open(ruta, "w") as f:
        json.dump(tiempos, f, indent=2)


if __name__ == "__main__":
    main()
