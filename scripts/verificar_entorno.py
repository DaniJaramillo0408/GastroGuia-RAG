import os
import platform
import sys
from datetime import datetime
from importlib.metadata import version, PackageNotFoundError
from common import client, db, MODELO_TEXTO, MODELO_IMAGEN, MODELO_CLIP_TEXTO

PAQUETES = ["pymongo", "fastapi", "uvicorn", "sentence-transformers", "langchain-text-splitters",
            "nltk", "pillow", "groq", "python-dotenv"]


def v(p):
    try:
        return version(p)
    except PackageNotFoundError:
        return "no instalado"


def main():
    lineas = [f"Fecha de verificacion: {datetime.now().isoformat(timespec='seconds')}",
              f"Python: {sys.version.split()[0]} ({platform.system()})"]
    lineas += [f"{p}: {v(p)}" for p in PAQUETES]
    info = db.command("buildInfo")
    hola = db.command("hello")
    lineas += [f"MongoDB (servidor): {info['version']}",
               f"Replica set: {hola.get('setName')} | nodos: {len(hola.get('hosts', []))}",
               f"Base de datos: {db.name}",
               f"Modelo de texto: {MODELO_TEXTO}",
               f"Modelo de imagen: {MODELO_IMAGEN}",
               f"Modelo CLIP para texto: {MODELO_CLIP_TEXTO}", "", "Colecciones:"]
    for c in sorted(db.list_collection_names()):
        opciones = db[c].options()
        lineas.append(f"  {c}: {db[c].count_documents({})} documentos | validador: "
                      f"{'si' if 'validator' in opciones else 'no'} ({opciones.get('validationLevel', '-')})")
        for i in db[c].list_indexes():
            lineas.append(f"    indice {i['name']}: {dict(i['key'])}")
        try:
            for i in db[c].list_search_indexes():
                lineas.append(f"    indice vectorial {i['name']}: {i.get('status')}")
        except Exception:
            pass
    texto = "\n".join(lineas)
    print(texto)
    os.makedirs("resultados", exist_ok=True)
    with open("resultados/evidencia_entorno.txt", "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    print("\nGuardado en resultados/evidencia_entorno.txt")


if __name__ == "__main__":
    main()
