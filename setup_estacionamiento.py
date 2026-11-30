# No requiere instalar nada: sqlite3 viene incluido con Python
import sqlite3
import os
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(__file__), "estacionamiento.db")


def crear_base_de_datos():
    """1) Crea (si no existe) la base de datos y la tabla 'espacios'."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS espacios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero INTEGER NOT NULL UNIQUE,
            estado TEXT NOT NULL DEFAULT 'libre',
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def agregar_espacios_iniciales(conn):
    """2) Inserta los 3 espacios de estacionamiento iniciales, todos libres.

    Solo los inserta si la tabla está vacía, para que correr el script
    más de una vez por error no duplique los espacios.
    """
    cantidad = conn.execute("SELECT COUNT(*) FROM espacios").fetchone()[0]
    if cantidad > 0:
        print(f"La tabla ya tiene {cantidad} espacio(s), no se insertan de nuevo.")
        return

    ahora = datetime.now(timezone.utc).isoformat()
    espacios_iniciales = [
        (1, "libre", ahora),
        (2, "libre", ahora),
        (3, "libre", ahora),
    ]
    conn.executemany(
        "INSERT INTO espacios (numero, estado, timestamp) VALUES (?, ?, ?)",
        espacios_iniciales
    )
    conn.commit()
    print("Se agregaron 3 espacios de estacionamiento (1, 2 y 3), todos en estado 'libre'.")


if __name__ == "__main__":
    conn = crear_base_de_datos()
    agregar_espacios_iniciales(conn)

    print("\nContenido actual de la tabla 'espacios':")
    for fila in conn.execute("SELECT * FROM espacios"):
        print(fila)

    conn.close()
