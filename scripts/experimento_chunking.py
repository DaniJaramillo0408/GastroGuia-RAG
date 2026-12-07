import csv
import json
import os
import re
import statistics
import sys
import time
import unicodedata
from difflib import SequenceMatcher
from common import db, contar_tokens
from app.servicios import buscar_chunks, generar_respuesta

K = 3
UMBRAL_COBERTURA = 0.8
ESTRATEGIAS = ["fixed-size", "sentence-aware", "semantic"]


def palabras(texto):
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", t)


def cobertura(pasaje, textos_chunks):
    """Fraccion de palabras del pasaje (en orden) que aparecen en los chunks recuperados.
    El pasaje se define sobre el documento original, asi que es la misma referencia para todas las estrategias."""
    objetivo = palabras(pasaje)
    cubiertas = set()
    for texto in textos_chunks:
        sm = SequenceMatcher(None, objetivo, palabras(texto), autojunk=False)
        for b in sm.get_matching_blocks():
            if b.size >= 3 or b.size == len(objetivo):
                cubiertas.update(range(b.a, b.a + b.size))
    return len(cubiertas) / len(objetivo) if objetivo else 0.0


def unidad_cubierta(unidad, chunks, clave_por_doc):
    mejor = 0.0
    for alt in unidad:
        textos = [c["chunk_texto"] for c in chunks if clave_por_doc.get(c["doc_id"]) == alt["doc"]]
        if textos:
            mejor = max(mejor, cobertura(alt["texto"], textos))
    return mejor


def evaluar(q, res, clave_por_doc):
    if not q["pasajes"]:
        return None
    unidades = q["pasajes"]
    cov_k = [unidad_cubierta(u, res, clave_por_doc) for u in unidades]
    recall = sum(c >= UMBRAL_COBERTURA for c in cov_k) / len(unidades)
    cov_1 = [unidad_cubierta(u, res[:1], clave_por_doc) for u in unidades]
    hit1 = any(c >= UMBRAL_COBERTURA for c in cov_1)
    rr = 0.0
    for i in range(len(res)):
        if any(unidad_cubierta(u, [res[i]], clave_por_doc) >= UMBRAL_COBERTURA for u in unidades):
            rr = 1 / (i + 1)
            break
    return {"recall": recall, "hit1": hit1, "rr": rr, "cobertura_media": statistics.mean(cov_k)}


def normalizar(t):
    return " ".join(palabras(t))


def main():
    con_rag = "--con-rag" in sys.argv
    preguntas = json.load(open("data/preguntas_prueba.json", encoding="utf-8"))
    docs = list(db.documentos.find({}, {"metadatos.clave": 1, "metadatos.tipo": 1, "contenido_texto": 1}))
    clave_por_doc = {d["_id"]: d["metadatos"]["clave"] for d in docs}
    estrategias = [e for e in ESTRATEGIAS if db.chunks.count_documents({"estrategia_chunking": e}) > 0]
    ruta_t = "resultados/tiempos_chunking.json"
    tiempos = json.load(open(ruta_t)) if os.path.exists(ruta_t) else {}

    tok_fichas = [contar_tokens(d["contenido_texto"]) for d in docs if d["metadatos"]["tipo"] != "guia"]
    tok_guias = [contar_tokens(d["contenido_texto"]) for d in docs if d["metadatos"]["tipo"] == "guia"]

    stats = {x["_id"]: x for x in db.chunks.aggregate([
        {"$group": {"_id": "$estrategia_chunking", "chunks": {"$sum": 1}, "tokens_media": {"$avg": "$num_tokens"},
                    "tokens_max": {"$max": "$num_tokens"}}}])}

    filas, resumen = [], {}
    for est in estrategias:
        evals, por_tipo, sin_resp_score = [], {}, None
        for q in preguntas:
            res = buscar_chunks(q["pregunta"], k=K, idioma=q["idioma"], estrategia=est)
            ev = evaluar(q, res, clave_por_doc)
            if ev:
                evals.append(ev)
                por_tipo.setdefault(q["tipo"], []).append(ev["recall"])
            elif res:
                sin_resp_score = res[0]["score"]
            respuesta, resp_ok = "", ""
            if con_rag and res:
                respuesta = generar_respuesta(q["pregunta"], res)
                resp_ok = int(all(normalizar(c) in normalizar(respuesta) for c in q["claves_respuesta"]))
                time.sleep(2)
            filas.append({
                "estrategia": est, "id": q["id"], "tipo": q["tipo"], "pregunta": q["pregunta"],
                "respuesta_esperada": q["respuesta_esperada"],
                "recall_k": "" if not ev else round(ev["recall"], 2),
                "acierto_top1": "" if not ev else int(ev["hit1"]),
                "rr": "" if not ev else round(ev["rr"], 2),
                "cobertura_media": "" if not ev else round(ev["cobertura_media"], 2),
                "score_top1_x1000": int(round(res[0]["score"] * 1000)) if res else "",
                "top1_texto": res[0]["chunk_texto"] if res else "",
                "respuesta_llm": respuesta, "respuesta_contiene_claves": resp_ok, "calidad_1_a_5": "",
            })
        n = len(evals)
        resumen[est] = {
            "recall": sum(e["recall"] for e in evals) / n, "hit1": sum(e["hit1"] for e in evals),
            "mrr": sum(e["rr"] for e in evals) / n, "n": n, "por_tipo": por_tipo, "sin_resp": sin_resp_score,
        }

    os.makedirs("resultados", exist_ok=True)
    with open("resultados/experimento_chunking.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)

    lineas = [
        f"Corpus: {len(tok_fichas)} fichas (media {statistics.mean(tok_fichas):.0f} tokens) y {len(tok_guias)} documentos "
        f"largos (min {min(tok_guias)}, max {max(tok_guias)} tokens). k={K}, umbral de cobertura={UMBRAL_COBERTURA}.", "",
        f"| Estrategia | Chunks | Tokens medios | Tokens max | Recall@{K} | Acierto top-1 | MRR | Fragmentar (s) | Embeddings (s) |",
        "|---|---|---|---|---|---|---|---|---|"]
    for est in estrategias:
        st, r, t = stats[est], resumen[est], tiempos.get(est, {})
        lineas.append(f"| {est} | {st['chunks']} | {st['tokens_media']:.1f} | {st['tokens_max']} | {r['recall']:.2f} | "
                      f"{r['hit1']}/{r['n']} | {r['mrr']:.2f} | {t.get('fragmentacion_s', '-')} | {t.get('embeddings_s', '-')} |")
    tipos = sorted({tp for r in resumen.values() for tp in r["por_tipo"]})
    lineas += ["", "Recall@%d por tipo de consulta" % K, "",
               "| Estrategia | " + " | ".join(tipos) + " | Score top-1 en consulta sin respuesta |",
               "|---|" + "---|" * len(tipos) + "---|"]
    for est in estrategias:
        r = resumen[est]
        celdas = [f"{statistics.mean(r['por_tipo'][tp]):.2f}" for tp in tipos]
        sr = f"{r['sin_resp']:.3f}" if r["sin_resp"] is not None else "-"
        lineas.append(f"| {est} | " + " | ".join(celdas) + f" | {sr} |")
    texto = "\n".join(lineas)
    with open("resultados/resumen_chunking.md", "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    print(texto)
    print("\nDetalle en resultados/experimento_chunking.csv (llena la columna calidad_1_a_5)")


if __name__ == "__main__":
    main()
