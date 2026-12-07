Corpus: 110 fichas (media 131 tokens) y 5 documentos largos (min 539, max 983 tokens). k=3, umbral de cobertura=0.8.

| Estrategia | Chunks | Tokens medios | Tokens max | Recall@3 | Acierto top-1 | MRR | Fragmentar (s) | Embeddings (s) |
|---|---|---|---|---|---|---|---|---|
| fixed-size | 224 | 89.0 | 121 | 0.87 | 6/9 | 0.83 | 5.07 | 4.01 |
| sentence-aware | 305 | 68.2 | 120 | 0.78 | 6/9 | 0.72 | 0.65 | 3.69 |
| semantic | 782 | 23.3 | 118 | 0.67 | 5/9 | 0.59 | 4.93 | 5.23 |

Recall@3 por tipo de consulta

| Estrategia | comparacion | filtro_idioma | hecho | varios_parrafos | Score top-1 en consulta sin respuesta |
|---|---|---|---|---|---|
| fixed-size | 1.00 | 1.00 | 1.00 | 0.42 | 0.774 |
| sentence-aware | 0.50 | 1.00 | 1.00 | 0.50 | 0.767 |
| semantic | 0.50 | 1.00 | 0.67 | 0.50 | 0.787 |
