import os
from PIL import Image
from common import db, modelo_imagen, MODELO_IMAGEN

EXT = {".jpg", ".jpeg", ".png", ".webp"}


def main():
    nuevas = 0
    for archivo in sorted(os.listdir("imagenes")):
        nombre, ext = os.path.splitext(archivo)
        if ext.lower() not in EXT:
            continue
        partes = nombre.rsplit("_", 1)
        slug = partes[0] if partes[-1].isdigit() else nombre
        doc = db.documentos.find_one({"metadatos.slug": slug, "metadatos.tipo": "descripcion", "idioma": "es"})
        if not doc:
            print("Sin documento para", archivo)
            continue
        ruta = f"imagenes/{archivo}"
        if db.imagenes.find_one({"ruta_archivo": ruta}, {"_id": 1}):
            continue
        img = Image.open(ruta).convert("RGB")
        m = doc["metadatos"]
        db.imagenes.insert_one({
            "doc_id": doc["_id"], "ruta_archivo": ruta,
            "descripcion": f"Fotografia de {m['producto']}.",
            "etiquetas": [slug.replace("_", " "), m["categoria_menu"], "producto"],
            "embedding": modelo_imagen().encode(img).tolist(), "modelo": MODELO_IMAGEN,
        })
        nuevas += 1
    print(nuevas, "imagenes nuevas. Total:", db.imagenes.count_documents({}))


if __name__ == "__main__":
    main()
