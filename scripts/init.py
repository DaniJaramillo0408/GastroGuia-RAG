from common import db
from scripts import validators


def main():
    db.command("ping")
    print("Conexion a Atlas verificada")
    validators.aplicar()
    usuario = db.usuarios.find_one({"correo": "usuario.prueba@example.com"})
    if not usuario:
        r = db.usuarios.insert_one({
            "nombre": "Usuario de prueba",
            "correo": "usuario.prueba@example.com",
            "activo": True,
            "historial_consultas": [],
        })
        print("Usuario de prueba creado:", r.inserted_id)
    else:
        print("Usuario de prueba existente:", usuario["_id"])


if __name__ == "__main__":
    main()
