# GastroGuia RAG

Sistema RAG NoSQL con MongoDB Atlas (M0), Python y FastAPI. Base de conocimiento de un restaurante con busqueda
semantica de texto, busqueda por palabras, busqueda de imagenes (imagen-imagen y texto-imagen) y generacion de
respuestas con un LLM (Groq).

## Modelos

| Uso | Modelo | Dimensiones |
|---|---|---|
| Texto (chunks y preguntas) | paraphrase-multilingual-MiniLM-L12-v2 (espanol e ingles, maximo 128 tokens) | 384 |
| Imagenes | clip-ViT-B-32 | 512 |
| Texto para buscar imagenes | sentence-transformers/clip-ViT-B-32-multilingual-v1 (mismo espacio que CLIP) | 512 |

Los vectores de MiniLM nunca se comparan con los de CLIP.

## Instalacion

1. python -m venv venv  y activar con  venv\Scripts\activate
2. pip install -r requirements.txt
3. Copiar .env.example a .env y completar MONGO_URI, DB_NAME y GROQ_API_KEY. El .env no se sube a Git.
4. En Atlas: permitir la IP de cada integrante (Network Access).

## Puesta en marcha (en este orden)

    python -m scripts.reset --si             (solo si hay datos de una version anterior)
    python -m scripts.init                    (colecciones con validadores y usuario de prueba)
    python -m scripts.indexes                 (indices normales y vectoriales; espera a que esten READY)
    python -m scripts.generar_dataset         (data/documentos.json y data/preguntas_prueba.json)
    python -m scripts.ingesta_documentos
    python -m scripts.ingesta_chunks          (las 3 estrategias)
    python -m scripts.ingesta_imagenes        (requiere las fotos en imagenes/, ver data/imagenes_requeridas.txt)
    python -m scripts.verificar_entorno       (guarda resultados/evidencia_entorno.txt)

## API

    uvicorn app.main:app --reload

Documentacion en http://127.0.0.1:8000/docs

- POST /search: tipo vectorial, texto o imagen; filtros idioma, fecha_desde, fecha_hasta, estrategia
- POST /rag: recupera chunks y genera la respuesta con Groq
- GET /users/{user_id}/history: historial embebido (ultimas 20) y consultas registradas

Cada consulta guarda en la coleccion consultas los chunks recuperados (ref_id, doc_id, score, posicion), k,
estrategia, modelo y filtros, para reconstruir el contexto enviado al LLM.

## Experimento de chunking

    python -m scripts.experimento_chunking            (recuperacion)
    python -m scripts.experimento_chunking --con-rag  (tambien genera y revisa respuestas del LLM)
    python -m scripts.agregacion

Las 10 consultas de prueba estan en data/preguntas_prueba.json con su respuesta esperada y su pasaje fuente.
La metrica compara cada chunk recuperado con el pasaje fuente del documento original (cobertura >= 0.8), que es
la misma referencia para todas las estrategias. Resultados en resultados/.

## Estructura

    app/            API (main.py) y servicios de busqueda
    scripts/        init, validators, indexes, reset, ingestas, experimento, verificacion
    esquemas/       validadores.json e indices_vectoriales.json (exportados por los scripts)
    data/           corpus y consultas de prueba
    resultados/     evidencias y resultados del experimento
