from importlib.metadata import version, PackageNotFoundError

PAQUETES = ["pymongo[srv]", "python-dotenv", "sentence-transformers", "pillow", "nltk",
            "langchain-text-splitters", "fastapi", "uvicorn", "groq", "numpy"]

lineas = []
for p in PAQUETES:
    base = p.split("[")[0]
    try:
        lineas.append(f"{p}=={version(base)}")
    except PackageNotFoundError:
        lineas.append(p)
with open("requirements.txt", "w") as f:
    f.write("\n".join(lineas) + "\n")
print("\n".join(lineas))
print("requirements.txt actualizado con las versiones instaladas")
