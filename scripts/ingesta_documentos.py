import json
from datetime import datetime
from common import db


def main():
    with open("data/documentos.json", encoding="utf-8") as f:
        docs = json.load(f)
    nuevos = 0
    for d in docs:
        m = d["metadatos"]
        if db.documentos.find_one({"metadatos.clave": m["clave"]}, {"_id": 1}):
            continue
        d["fecha"] = datetime.fromisoformat(d["fecha"])
        db.documentos.insert_one(d)
        nuevos += 1
    print(nuevos, "documentos nuevos. Total en la coleccion:", db.documentos.count_documents({}))


if __name__ == "__main__":
    main()
