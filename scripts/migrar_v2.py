from common import db


def main():
    actualizados = 0
    for d in db.documentos.find({"metadatos.clave": {"$exists": False}}, {"idioma": 1, "metadatos": 1}):
        m = d["metadatos"]
        tipo = "descripcion" if m.get("tipo") == "descripcion_en" else m.get("tipo")
        if not m.get("slug") or not tipo:
            print("Sin slug o tipo, se deja igual:", d["_id"])
            continue
        db.documentos.update_one({"_id": d["_id"]}, {
            "$set": {"metadatos.clave": f"{m['slug']}:{tipo}:{d['idioma']}", "metadatos.tipo": tipo},
            "$unset": {"imagenes": ""}})
        actualizados += 1
    print(actualizados, "documentos actualizados sin borrar nada. Total:", db.documentos.count_documents({}))


if __name__ == "__main__":
    main()
