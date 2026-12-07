import sys
from common import db

COLECCIONES = ["documentos", "chunks", "imagenes", "consultas", "usuarios"]


def main():
    if "--si" not in sys.argv:
        print("Esto borra las colecciones", COLECCIONES, "de", db.name)
        print("Para confirmar ejecuta: python -m scripts.reset --si")
        return
    for c in COLECCIONES:
        db.drop_collection(c)
        print("Borrada:", c)


if __name__ == "__main__":
    main()
