import sqlite3
from typing import Optional, Dict


def conectar_cache(path):
    conn = sqlite3.connect(path)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS cache_geografico (
            cep TEXT PRIMARY KEY,
            latitude REAL,
            longitude REAL,
            display_name TEXT,
            status TEXT,
            data_consulta TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    return conn


def buscar_cache(conn, cep):
    cursor = conn.execute("""
        SELECT latitude, longitude, display_name, status
        FROM cache_geografico
        WHERE cep = ?
    """, (cep,))

    resultado = cursor.fetchone()

    if resultado is None:
        return None

    latitude, longitude, display_name, status = resultado

    return {
        "coord": (latitude, longitude) if latitude is not None and longitude is not None else None,
        "display_name": display_name,
        "status": status
    }


def salvar_cache(conn, cep, dados):
    coord = dados.get("coord")

    latitude = coord[0] if coord else None
    longitude = coord[1] if coord else None

    status = "OK" if coord else "NAO_ENCONTRADO"

    conn.execute("""
        INSERT INTO cache_geografico (
            cep, latitude, longitude, display_name,
            status, data_consulta
        )
        VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(cep) DO UPDATE SET
            latitude = excluded.latitude,
            longitude = excluded.longitude,
            display_name = excluded.display_name,
            status = excluded.status,
            data_consulta = CURRENT_TIMESTAMP
    """, (
        cep,
        latitude,
        longitude,
        dados.get("display_name"),
        status
    ))

    conn.commit()