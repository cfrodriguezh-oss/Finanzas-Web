"""
Capa de abstracción de base de datos para la aplicación Mis Finanzas.

Soporta dos modos:
- local: SQLite tradicional (funciona offline)
- turso: Base de datos en la nube usando Turso (recomendado para acceso web)

Esto permite que la misma aplicación funcione tanto en local como en la web.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
import os
import pandas as pd

# ============================================
# CONFIGURACIÓN (soporta local, variables de entorno y Streamlit Secrets)
# ============================================

def _get_secret(key, default=None):
    """Obtiene un secreto desde st.secrets (Streamlit Cloud) o variables de entorno."""
    try:
        import streamlit as st
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.getenv(key, default)


# Determinar modo
_db_mode = _get_secret("DB_MODE", "local").lower()

# Credenciales de Turso (pueden venir de secrets o variables de entorno)
TURSO_DATABASE_URL = _get_secret("TURSO_DATABASE_URL")
TURSO_AUTH_TOKEN = _get_secret("TURSO_AUTH_TOKEN")

# Decidir modo final
if TURSO_DATABASE_URL and TURSO_AUTH_TOKEN:
    DB_MODE = "turso"
else:
    DB_MODE = _db_mode

# Para modo local
LOCAL_DB_PATH = Path("data/finanzas.db")


# ============================================
# CONEXIÓN
# ============================================

def get_connection():
    """
    Devuelve una conexión a la base de datos según el modo configurado.
    """
    if DB_MODE == "turso":
        return _get_turso_connection()
    else:
        return _get_local_connection()


def _get_local_connection():
    """Conexión a SQLite local"""
    LOCAL_DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(LOCAL_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _get_turso_connection():
    """Conexión a Turso (libSQL en la nube)"""
    try:
        import libsql
    except ImportError:
        raise ImportError(
            "Para usar modo Turso necesitas instalar: pip install libsql\n"
            "O agrega 'libsql' a tu requirements.txt"
        )
    
    if not TURSO_DATABASE_URL or not TURSO_AUTH_TOKEN:
        raise ValueError(
            "No se encontraron las credenciales de Turso.\n\n"
            "Asegúrate de configurar TURSO_DATABASE_URL y TURSO_AUTH_TOKEN "
            "en las variables de entorno (local) o en los Secrets de Streamlit Cloud."
        )
    
    conn = libsql.connect(
        database=TURSO_DATABASE_URL,
        auth_token=TURSO_AUTH_TOKEN
    )
    return conn


# ============================================
# INICIALIZACIÓN
# ============================================

def init_database():
    """
    Crea las tablas necesarias si no existen.
    Esta función es compatible tanto con SQLite local como con Turso.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Tabla de INGRESOS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingresos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            descripcion TEXT,
            categoria TEXT NOT NULL,
            monto REAL NOT NULL,
            notas TEXT,
            cuenta_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabla de GASTOS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gastos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            descripcion TEXT,
            categoria TEXT NOT NULL,
            monto REAL NOT NULL,
            notas TEXT,
            cuenta_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabla de INVERSIONES
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inversiones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            nombre TEXT NOT NULL,
            tipo TEXT NOT NULL,
            monto REAL NOT NULL,
            rendimiento_esperado REAL,
            notas TEXT,
            cuenta_origen_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabla de PRESUPUESTOS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS presupuestos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mes TEXT NOT NULL,
            categoria TEXT NOT NULL,
            monto_presupuestado REAL NOT NULL,
            UNIQUE(mes, categoria)
        )
    """)

    # Tabla de METAS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS metas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            monto_objetivo REAL NOT NULL,
            fecha_objetivo TEXT,
            monto_acumulado REAL DEFAULT 0,
            notas TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabla de CUENTAS (con soporte para reconciliación)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cuentas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL,
            saldo_inicial REAL DEFAULT 0,
            saldo_reportado REAL,
            fecha_saldo_reportado TEXT,
            notas TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ============================================
# UTILIDADES
# ============================================

def is_cloud_mode():
    """Devuelve True si la aplicación está usando base de datos en la nube."""
    return DB_MODE == "turso"


def get_database_info():
    """Devuelve información útil sobre la base de datos actual."""
    if is_cloud_mode():
        return {
            "modo": "Turso (Nube)",
            "url": TURSO_DATABASE_URL,
            "persistente": True,
            "acceso_web": True
        }
    else:
        return {
            "modo": "SQLite Local",
            "ruta": str(LOCAL_DB_PATH),
            "persistente": False,
            "acceso_web": False
        }


# ============================================
# FUNCIONES DE CONVENIENCIA (compatibilidad)
# ============================================

def ejecutar_query(query, params=()):
    """
    Ejecuta una consulta que modifica datos (INSERT, UPDATE, DELETE).
    Devuelve el ID del último registro insertado cuando aplica.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    
    # Intentar obtener el último ID insertado (compatible con ambos backends)
    last_id = None
    try:
        if hasattr(cursor, "lastrowid") and cursor.lastrowid is not None:
            last_id = cursor.lastrowid
        else:
            # Para Turso a veces necesitamos hacer una consulta extra
            cursor.execute("SELECT last_insert_rowid()")
            result = cursor.fetchone()
            if result:
                last_id = result[0]
    except Exception:
        pass
    
    conn.close()
    return last_id


def obtener_dataframe(query, params=()):
    """
    Obtiene datos como DataFrame de pandas.
    Compatible con SQLite local y Turso (libsql).
    """
    conn = get_connection()
    
    try:
        # Intento normal (funciona bien en SQLite local)
        df = pd.read_sql_query(query, conn, params=params)
    except Exception:
        # Fallback para Turso / libsql
        cursor = conn.cursor()
        cursor.execute(query, params if params else ())
        rows = cursor.fetchall()
        
        if rows:
            # Obtener nombres de columnas
            if hasattr(cursor, "description") and cursor.description:
                columns = [desc[0] for desc in cursor.description]
            else:
                # Fallback si no hay descripción
                columns = [f"col_{i}" for i in range(len(rows[0]))]
            
            df = pd.DataFrame(rows, columns=columns)
        else:
            df = pd.DataFrame()
        
        cursor.close()
    
    conn.close()
    return df