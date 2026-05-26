"""
Mi Primer Proyecto: Rastreador de Finanzas Personales
Aplicación construida paso a paso con Streamlit + Python

Este archivo contiene toda la aplicación. Está comentado para que puedas entenderlo.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, date
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

# Nueva capa de base de datos (soporta local y nube)
from database import (
    get_connection,
    init_database,
    is_cloud_mode,
    get_database_info,
    ejecutar_query,
    obtener_dataframe
)

# ============================================
# CONFIGURACIÓN INICIAL
# ============================================

st.set_page_config(
    page_title="Mis Finanzas",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# SISTEMA DE TEMAS CONFIGURABLE
# ============================================

def obtener_temas_disponibles():
    """Devuelve los temas disponibles con sus configuraciones de color"""
    return {
        "Oscuro Profesional": {
            "nombre": "Oscuro Profesional",
            "descripcion": "Elegante y moderno (recomendado)",
            "app_bg": "linear-gradient(135deg, #0f172a 0%, #1e293b 100%)",
            "sidebar_bg": "#0f172a",
            "card_bg": "#1e293b",
            "card_border": "#334155",
            "metric_bg": "#1e293b",
            "metric_border": "#475569",
            "metric_value_color": "#f1f5f9",
            "text_primary": "#f1f5f9",
            "text_secondary": "#cbd5e1",
            "accent_color": "#6366f1",
            "button_bg": "#6366f1",
            "button_hover": "#4f46e5",
        },
        "Alto Contraste": {
            "nombre": "Alto Contraste",
            "descripcion": "Máxima legibilidad (ideal para pantallas)",
            "app_bg": "#0a0f1a",
            "sidebar_bg": "#0a0f1a",
            "card_bg": "#111827",
            "card_border": "#374151",
            "metric_bg": "#1f2937",
            "metric_border": "#4b5563",
            "metric_value_color": "#ffffff",
            "text_primary": "#ffffff",
            "text_secondary": "#d1d5db",
            "accent_color": "#3b82f6",
            "button_bg": "#3b82f6",
            "button_hover": "#2563eb",
        },
        "Oscuro Suave": {
            "nombre": "Oscuro Suave",
            "descripcion": "Más suave y relajado",
            "app_bg": "linear-gradient(135deg, #1e293b 0%, #334155 100%)",
            "sidebar_bg": "#1e293b",
            "card_bg": "#334155",
            "card_border": "#475569",
            "metric_bg": "#475569",
            "metric_border": "#64748b",
            "metric_value_color": "#f8fafc",
            "text_primary": "#f1f5f9",
            "text_secondary": "#94a3b8",
            "accent_color": "#8b5cf6",
            "button_bg": "#8b5cf6",
            "button_hover": "#7c3aed",
        }
    }


def aplicar_estilo_visual(tema_nombre="Oscuro Profesional"):
    """Aplica el tema visual seleccionado por el usuario"""
    
    temas = obtener_temas_disponibles()
    t = temas.get(tema_nombre, temas["Oscuro Profesional"])
    
    css = f"""
    <style>
    /* Fondo principal */
    .stApp {{
        background: {t['app_bg']};
        color: {t['text_primary']};
    }}
    
    /* Sidebar - mejor contraste */
    [data-testid="stSidebar"] {{
        background-color: {t['sidebar_bg']} !important;
        border-right: 1px solid {t['card_border']};
    }}
    
    [data-testid="stSidebar"] * {{
        color: {t['text_primary']} !important;
    }}
    
    [data-testid="stSidebar"] .stMarkdown, 
    [data-testid="stSidebar"] .stCaption {{
        color: {t['text_secondary']} !important;
    }}
    
    /* Contenedores y tarjetas */
    .stContainer, 
    div[data-testid="stVerticalBlock"] > div:has(> div) {{
        background-color: {t['card_bg']} !important;
        border: 1px solid {t['card_border']} !important;
        border-radius: 12px;
    }}
    
    /* Métricas - más destacadas */
    [data-testid="stMetric"] {{
        background-color: {t['metric_bg']} !important;
        border: 2px solid {t['metric_border']} !important;
        border-radius: 12px;
        padding: 14px 18px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}
    
    [data-testid="stMetric"]:hover {{
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }}
    
    [data-testid="stMetricValue"] {{
        color: {t['metric_value_color']} !important;
        font-weight: 700 !important;
        font-size: 1.35rem !important;
    }}
    
    [data-testid="stMetricLabel"] {{
        color: {t['text_secondary']} !important;
        font-weight: 500;
    }}
    
    /* Headers */
    h1, h2, h3, h4 {{
        color: {t['text_primary']} !important;
        font-weight: 600;
    }}
    
    /* Botones principales */
    .stButton > button {{
        background-color: {t['button_bg']} !important;
        color: white !important;
        border: none !important;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1rem;
        transition: all 0.2s ease;
    }}
    
    .stButton > button:hover {{
        background-color: {t['button_hover']} !important;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }}
    
    /* Inputs */
    .stSelectbox, .stNumberInput, .stTextInput, .stTextArea {{
        background-color: {t['card_bg']};
    }}
    
    /* Dataframes */
    .stDataFrame {{
        border: 1px solid {t['card_border']};
        border-radius: 8px;
    }}
    
    /* Expanders */
    .streamlit-expanderHeader {{
        background-color: {t['card_bg']} !important;
        border: 1px solid {t['card_border']} !important;
        border-radius: 8px;
    }}
    
    /* Texto secundario */
    .stMarkdown, .stCaption {{
        color: {t['text_secondary']};
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def configurar_tema_plotly_profesional(tema_nombre="Oscuro Profesional"):
    """
    Crea un tema de Plotly adaptado al tema visual seleccionado.
    """
    temas = obtener_temas_disponibles()
    t = temas.get(tema_nombre, temas["Oscuro Profesional"])
    
    tema = go.layout.Template()
    
    # Colores de fondo adaptados al tema
    tema.layout.paper_bgcolor = t['card_bg']
    tema.layout.plot_bgcolor = t['card_bg']
    tema.layout.font = dict(color=t['text_primary'], family="Segoe UI, Roboto, sans-serif", size=13)
    
    # Gridlines
    tema.layout.xaxis = dict(
        gridcolor=t['card_border'],
        linecolor=t['metric_border'],
        zerolinecolor=t['metric_border'],
        tickfont=dict(color=t['text_secondary'])
    )
    tema.layout.yaxis = dict(
        gridcolor=t['card_border'],
        linecolor=t['metric_border'],
        zerolinecolor=t['metric_border'],
        tickfont=dict(color=t['text_secondary'])
    )
    
    # Paleta de colores (mantenemos consistente)
    tema.layout.colorway = [
        "#6366f1", "#22c55e", "#f59e0b", "#ef4444",
        "#06b6d4", "#8b5cf6", "#ec4899", "#14b8a6"
    ]
    
    # Hover y leyenda adaptados
    hover_bg = t['sidebar_bg'] if "linear" in t['app_bg'] else t['app_bg']
    tema.layout.hoverlabel = dict(
        bgcolor=hover_bg,
        bordercolor=t['metric_border'],
        font=dict(color=t['text_primary'], size=12)
    )
    
    tema.layout.legend = dict(
        bgcolor=t['card_bg'],
        bordercolor=t['card_border'],
        font=dict(color=t['text_primary'])
    )
    
    tema.layout.margin = dict(l=60, r=30, t=50, b=50)
    
    pio.templates["finanzas_profesional"] = tema
    pio.templates.default = "finanzas_profesional"


# ============================================
# INICIALIZACIÓN DEL TEMA (configurable)
# ============================================

# Inicializamos el tema en session_state si no existe
if "tema_seleccionado" not in st.session_state:
    st.session_state.tema_seleccionado = "Oscuro Profesional"

# Aplicamos el estilo según el tema elegido
aplicar_estilo_visual(st.session_state.tema_seleccionado)
configurar_tema_plotly_profesional(st.session_state.tema_seleccionado)

# Carpeta de datos
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "finanzas.db"

# Categorías predefinidas (puedes agregar más después)
CATEGORIAS_INGRESOS = ["Salario", "Freelance", "Inversiones", "Regalos", "Reembolsos", "Otros"]
CATEGORIAS_GASTOS = ["Comida", "Transporte", "Renta/Hipoteca", "Servicios", "Salud", 
                     "Entretenimiento", "Ropa", "Educación", "Suscripciones", "Otros"]
CATEGORIAS_INVERSIONES = ["Acciones/ETFs", "Criptomonedas", "Fondos de inversión", 
                          "Bienes raíces", "Ahorro de alto rendimiento", "Otros"]

# Tipos de cuentas
TIPOS_CUENTA = ["Débito", "Crédito", "Ahorro", "Inversión", "Efectivo", "Otro"]

# ============================================
# NOTA: Las funciones de base de datos ahora están en database.py
# (get_connection, init_database, ejecutar_query, obtener_dataframe)
# Esto permite soportar tanto SQLite local como bases de datos en la nube (Turso).
# ============================================

# ============================================
# FUNCIONES DE CÁLCULO Y PROYECCIONES
# ============================================

def calcular_valor_futuro(aporte_mensual, tasa_anual, anos, aporte_inicial=0):
    """
    Calcula el valor futuro usando la fórmula de interés compuesto
    con aportaciones mensuales.
    
    Fórmula simplificada:
    FV = P * (((1 + r)^n - 1) / r) * (1 + r)   +  P0 * (1 + r)^n
    donde:
    - P = aporte mensual
    - r = tasa mensual
    - n = número de meses
    - P0 = capital inicial
    """
    if tasa_anual <= 0:
        # Sin rendimiento, solo suma de aportaciones
        return aporte_inicial + (aporte_mensual * 12 * anos)
    
    r_mensual = tasa_anual / 100 / 12
    n_meses = int(anos * 12)
    
    # Valor futuro de las aportaciones mensuales
    if r_mensual > 0:
        fv_aportes = aporte_mensual * (((1 + r_mensual) ** n_meses - 1) / r_mensual)
    else:
        fv_aportes = aporte_mensual * n_meses
    
    # Valor futuro del capital inicial
    fv_inicial = aporte_inicial * ((1 + r_mensual) ** n_meses)
    
    return fv_inicial + fv_aportes

def obtener_resumen_financiero():
    """Calcula totales generales"""
    total_ingresos = obtener_dataframe(
        "SELECT COALESCE(SUM(monto), 0) as total FROM ingresos"
    ).iloc[0]['total']
    
    total_gastos = obtener_dataframe(
        "SELECT COALESCE(SUM(monto), 0) as total FROM gastos"
    ).iloc[0]['total']
    
    total_inversiones = obtener_dataframe(
        "SELECT COALESCE(SUM(monto), 0) as total FROM inversiones"
    ).iloc[0]['total']
    
    ahorro_total = total_ingresos - total_gastos
    
    return {
        "total_ingresos": total_ingresos,
        "total_gastos": total_gastos,
        "total_inversiones": total_inversiones,
        "ahorro_neto": ahorro_total
    }

def obtener_mes_actual():
    """Devuelve el mes actual en formato YYYY-MM"""
    return datetime.now().strftime("%Y-%m")

def generar_lista_meses(meses_futuros=18, meses_pasados=6):
    """
    Genera una lista de meses en formato YYYY-MM.
    Útil para planificación presupuestaria (pasado + futuro).
    Devuelve lista ordenada de más antiguo a más reciente.
    """
    from datetime import datetime
    from datetime import timedelta
    
    hoy = datetime.now().replace(day=1)
    
    # Ir hacia atrás aproximadamente (usamos 30 días como aproximación)
    inicio = hoy
    for _ in range(meses_pasados):
        # Retroceder un mes
        if inicio.month == 1:
            inicio = inicio.replace(year=inicio.year-1, month=12)
        else:
            inicio = inicio.replace(month=inicio.month-1)
    
    meses = []
    mes_actual = inicio
    total_meses = meses_pasados + meses_futuros + 1
    
    for _ in range(total_meses):
        meses.append(mes_actual.strftime("%Y-%m"))
        # Avanzar un mes
        if mes_actual.month == 12:
            mes_actual = mes_actual.replace(year=mes_actual.year+1, month=1)
        else:
            mes_actual = mes_actual.replace(month=mes_actual.month+1)
    
    return meses

def formatear_mes_legible(mes_yyyy_mm):
    """Convierte '2025-06' en 'Junio 2025' para mostrar al usuario"""
    dt = datetime.strptime(mes_yyyy_mm, "%Y-%m")
    meses_es = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }
    return f"{meses_es[dt.month]} {dt.year}"

def obtener_gastos_del_mes(mes):
    """Obtiene todos los gastos de un mes específico (formato YYYY-MM)"""
    query = """
        SELECT categoria, SUM(monto) as gastado
        FROM gastos
        WHERE strftime('%Y-%m', fecha) = ?
        GROUP BY categoria
    """
    return obtener_dataframe(query, (mes,))

def obtener_presupuesto_del_mes(mes):
    """Obtiene los presupuestos definidos para un mes"""
    query = """
        SELECT categoria, monto_presupuestado
        FROM presupuestos
        WHERE mes = ?
    """
    return obtener_dataframe(query, (mes,))

def guardar_presupuesto(mes, categoria, monto):
    """Guarda o actualiza el presupuesto de una categoría en un mes"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO presupuestos (mes, categoria, monto_presupuestado)
        VALUES (?, ?, ?)
        ON CONFLICT(mes, categoria) 
        DO UPDATE SET monto_presupuestado = excluded.monto_presupuestado
    """, (mes, categoria, monto))
    conn.commit()
    conn.close()

# ============================================
# FUNCIONES PARA METAS DE AHORRO
# ============================================

def obtener_todas_metas():
    """Obtiene todas las metas ordenadas por fecha objetivo"""
    return obtener_dataframe("""
        SELECT id, nombre, monto_objetivo, fecha_objetivo, monto_acumulado, notas
        FROM metas
        ORDER BY COALESCE(fecha_objetivo, '9999-12-31'), created_at
    """)

def crear_meta(nombre, monto_objetivo, fecha_objetivo, notas=""):
    """Crea una nueva meta"""
    query = """
        INSERT INTO metas (nombre, monto_objetivo, fecha_objetivo, monto_acumulado, notas)
        VALUES (?, ?, ?, 0, ?)
    """
    ejecutar_query(query, (nombre, monto_objetivo, fecha_objetivo, notas))

def actualizar_monto_meta(meta_id, nuevo_monto):
    """Actualiza el monto acumulado de una meta"""
    conn = get_connection()
    conn.execute("UPDATE metas SET monto_acumulado = ? WHERE id = ?", (nuevo_monto, meta_id))
    conn.commit()
    conn.close()

def eliminar_meta(meta_id):
    """Elimina una meta"""
    conn = get_connection()
    conn.execute("DELETE FROM metas WHERE id = ?", (meta_id,))
    conn.commit()
    conn.close()

# ============================================
# FUNCIONES PARA CUENTAS (NUEVO)
# ============================================

def obtener_todas_cuentas():
    """Obtiene todas las cuentas ordenadas por nombre (incluyendo datos de reconciliación)"""
    return obtener_dataframe("""
        SELECT id, nombre, tipo, saldo_inicial, saldo_reportado, fecha_saldo_reportado, notas
        FROM cuentas
        ORDER BY nombre
    """)

def crear_cuenta(nombre, tipo, saldo_inicial=0.0, notas=""):
    """Crea una nueva cuenta"""
    query = """
        INSERT INTO cuentas (nombre, tipo, saldo_inicial, notas)
        VALUES (?, ?, ?, ?)
    """
    ejecutar_query(query, (nombre, tipo, saldo_inicial, notas))

def actualizar_cuenta(cuenta_id, nombre, tipo, saldo_inicial, notas=""):
    """Actualiza los datos básicos de una cuenta"""
    conn = get_connection()
    conn.execute("""
        UPDATE cuentas 
        SET nombre = ?, tipo = ?, saldo_inicial = ?, notas = ?
        WHERE id = ?
    """, (nombre, tipo, saldo_inicial, notas, cuenta_id))
    conn.commit()
    conn.close()

def eliminar_cuenta(cuenta_id):
    """Elimina una cuenta (solo si no tiene movimientos)"""
    conn = get_connection()
    # Verificar si tiene movimientos
    ingresos = conn.execute("SELECT COUNT(*) FROM ingresos WHERE cuenta_id = ?", (cuenta_id,)).fetchone()[0]
    gastos = conn.execute("SELECT COUNT(*) FROM gastos WHERE cuenta_id = ?", (cuenta_id,)).fetchone()[0]
    inversiones = conn.execute("SELECT COUNT(*) FROM inversiones WHERE cuenta_origen_id = ?", (cuenta_id,)).fetchone()[0]
    
    if ingresos > 0 or gastos > 0 or inversiones > 0:
        conn.close()
        return False  # No se puede eliminar
    
    conn.execute("DELETE FROM cuentas WHERE id = ?", (cuenta_id,))
    conn.commit()
    conn.close()
    return True


# ============================================
# FUNCIONES DE RECONCILIACIÓN DE SALDOS (NUEVO)
# ============================================

def actualizar_saldo_reportado(cuenta_id, saldo_reportado, fecha=None):
    """
    Permite al usuario reportar el saldo real actual de una cuenta.
    A partir de esta fecha, el cálculo de saldo usará este valor como base.
    """
    if fecha is None:
        fecha = date.today().isoformat()
    
    conn = get_connection()
    conn.execute("""
        UPDATE cuentas 
        SET saldo_reportado = ?, fecha_saldo_reportado = ?
        WHERE id = ?
    """, (saldo_reportado, fecha, cuenta_id))
    conn.commit()
    conn.close()


def limpiar_saldo_reportado(cuenta_id):
    """Elimina el saldo reportado para volver al cálculo tradicional."""
    conn = get_connection()
    conn.execute("""
        UPDATE cuentas 
        SET saldo_reportado = NULL, fecha_saldo_reportado = NULL
        WHERE id = ?
    """, (cuenta_id,))
    conn.commit()
    conn.close()


def obtener_info_reconciliacion(cuenta_id):
    """Devuelve información de la última reconciliación de una cuenta."""
    conn = get_connection()
    row = conn.execute("""
        SELECT saldo_reportado, fecha_saldo_reportado 
        FROM cuentas WHERE id = ?
    """, (cuenta_id,)).fetchone()
    conn.close()
    
    if row and row[0] is not None:
        return {
            "saldo_reportado": row[0],
            "fecha": row[1],
            "tiene_reconciliacion": True
        }
    return {"tiene_reconciliacion": False}


def calcular_saldo_cuenta(cuenta_id):
    """
    Calcula el saldo actual de una cuenta.
    
    Lógica:
    - Si el usuario reportó un saldo real en una fecha → usa ese como base
      y solo cuenta las transacciones DESPUÉS de esa fecha.
    - Si no hay reporte → usa el saldo_inicial tradicional.
    """
    conn = get_connection()
    
    # Obtener información de la cuenta
    row = conn.execute("""
        SELECT saldo_inicial, saldo_reportado, fecha_saldo_reportado 
        FROM cuentas WHERE id = ?
    """, (cuenta_id,)).fetchone()
    
    if not row:
        conn.close()
        return 0.0
    
    saldo_inicial, saldo_reportado, fecha_reporte = row
    
    # Determinar punto de partida y fecha desde la cual contar transacciones
    if saldo_reportado is not None and fecha_reporte:
        # Usamos el saldo reportado por el usuario como base
        saldo = saldo_reportado or 0.0
        fecha_desde = fecha_reporte
    else:
        # Comportamiento tradicional
        saldo = saldo_inicial or 0.0
        fecha_desde = None
    
    # Construir condición de fecha
    if fecha_desde:
        # Solo transacciones después de la fecha de reporte
        fecha_cond = f"AND fecha > '{fecha_desde}'"
    else:
        fecha_cond = ""
    
    # Ingresos
    query_ing = f"""
        SELECT COALESCE(SUM(monto), 0) FROM ingresos 
        WHERE cuenta_id = ? {fecha_cond}
    """
    ingresos = conn.execute(query_ing, (cuenta_id,)).fetchone()[0]
    saldo += ingresos or 0
    
    # Gastos
    query_gas = f"""
        SELECT COALESCE(SUM(monto), 0) FROM gastos 
        WHERE cuenta_id = ? {fecha_cond}
    """
    gastos = conn.execute(query_gas, (cuenta_id,)).fetchone()[0]
    saldo -= gastos or 0
    
    # Inversiones salidas
    query_inv = f"""
        SELECT COALESCE(SUM(monto), 0) FROM inversiones 
        WHERE cuenta_origen_id = ? {fecha_cond}
    """
    inversiones = conn.execute(query_inv, (cuenta_id,)).fetchone()[0]
    saldo -= inversiones or 0
    
    conn.close()
    return round(saldo, 2)

def obtener_cuentas_con_saldo():
    """Devuelve un DataFrame con todas las cuentas + su saldo actual + info de reconciliación"""
    df = obtener_todas_cuentas()
    if df.empty:
        return df
    
    saldos = []
    reconciliados = []
    fechas = []
    
    for _, row in df.iterrows():
        cid = int(row['id'])
        saldo = calcular_saldo_cuenta(cid)
        saldos.append(saldo)
        
        info = obtener_info_reconciliacion(cid)
        reconciliados.append(info.get("tiene_reconciliacion", False))
        fechas.append(info.get("fecha"))
    
    df['saldo_actual'] = saldos
    df['reconciliado'] = reconciliados
    df['fecha_reconciliacion'] = fechas
    
    # Para tarjetas de crédito mostramos la deuda como positiva
    df['deuda'] = df.apply(
        lambda r: abs(r['saldo_actual']) if r['tipo'] == 'Crédito' and r['saldo_actual'] < 0 else 0, 
        axis=1
    )
    
    return df

def asegurar_cuentas_por_defecto():
    """Crea cuentas básicas la primera vez que se abre la app"""
    df = obtener_todas_cuentas()
    if not df.empty:
        return
    
    cuentas_default = [
        ("Efectivo", "Efectivo", 0),
        ("Tarjeta Débito", "Débito", 0),
        ("Tarjeta de Crédito", "Crédito", 0),
        ("Cuenta de Ahorro", "Ahorro", 0),
    ]
    
    for nombre, tipo, inicial in cuentas_default:
        crear_cuenta(nombre, tipo, inicial, "Cuenta creada automáticamente")

# ============================================
# FUNCIONES AVANZADAS PARA PROYECCIONES REALES
# ============================================

def obtener_ahorro_mensual_historico():
    """
    Calcula el ahorro neto (ingresos - gastos) por cada mes que tenga datos.
    Devuelve un DataFrame con columnas: mes, ahorro
    """
    query = """
        WITH ingresos_mes AS (
            SELECT strftime('%Y-%m', fecha) as mes, SUM(monto) as total
            FROM ingresos
            GROUP BY mes
        ),
        gastos_mes AS (
            SELECT strftime('%Y-%m', fecha) as mes, SUM(monto) as total
            FROM gastos
            GROUP BY mes
        )
        SELECT 
            COALESCE(i.mes, g.mes) as mes,
            COALESCE(i.total, 0) - COALESCE(g.total, 0) as ahorro
        FROM ingresos_mes i
        FULL OUTER JOIN gastos_mes g ON i.mes = g.mes
        ORDER BY mes
    """
    return obtener_dataframe(query)

def calcular_ahorro_promedio_real(ultimos_meses=6):
    """
    Calcula el ahorro promedio mensual usando los últimos N meses con datos.
    Si no hay suficientes datos, usa todo el histórico.
    """
    df = obtener_ahorro_mensual_historico()
    if df.empty:
        return 0.0
    
    df = df.sort_values('mes', ascending=False).head(ultimos_meses)
    if len(df) == 0:
        return 0.0
    return round(df['ahorro'].mean(), 2)

def obtener_tasa_cumplimiento_presupuesto(mes):
    """
    Calcula qué porcentaje del presupuesto se cumplió en un mes
    (100% = gastó exactamente lo presupuestado, >100% = se pasó)
    """
    df_pres = obtener_presupuesto_del_mes(mes)
    if df_pres.empty:
        return None
    
    df_gas = obtener_gastos_del_mes(mes)
    merged = df_pres.merge(df_gas, on='categoria', how='left')
    merged['gastado'] = merged['gastado'].fillna(0)
    
    total_pres = merged['monto_presupuestado'].sum()
    total_gas = merged['gastado'].sum()
    
    if total_pres == 0:
        return None
    return round((total_gas / total_pres) * 100, 1)

# ============================================
# INICIALIZACIÓN
# ============================================

init_database()
asegurar_cuentas_por_defecto()

# Mostrar información del modo de base de datos
if is_cloud_mode():
    st.sidebar.success("🌐 Ejecutando en la Nube (Turso)")
    info = get_database_info()
    st.sidebar.caption(f"Base: {info.get('url', 'Turso')}")
else:
    st.sidebar.caption("💻 Modo Local (SQLite en tu computadora)")

# ============================================
# INTERFAZ DE USUARIO (UI)
# ============================================

st.title("💰 Mis Finanzas Personales")
st.caption("Tu primer rastreador de ingresos, gastos e inversiones • Hecho con Python y Streamlit")

# --- MENÚ LATERAL ---
st.sidebar.header("📍 Navegación")

pagina = st.sidebar.radio(
    "Elige una sección:",
    options=[
        "📊 Dashboard",
        "💵 Ingresos",
        "🧾 Gastos",
        "📈 Inversiones",
        "💳 Mis Cuentas",
        "🎯 Presupuesto",
        "🏆 Metas de Ahorro",
        "🔮 Proyecciones",
        "⚙️ Configuración"
    ],
    index=0
)

st.sidebar.divider()

# --- SELECTOR DE TEMA (Configurable) ---
st.sidebar.header("🎨 Apariencia")

temas_disponibles = list(obtener_temas_disponibles().keys())

tema_elegido = st.sidebar.selectbox(
    "Elige un tema visual",
    options=temas_disponibles,
    index=temas_disponibles.index(st.session_state.tema_seleccionado),
    help="Cambia el estilo de la aplicación. Se aplica inmediatamente."
)

# Si el usuario cambió el tema, lo guardamos y recargamos
if tema_elegido != st.session_state.tema_seleccionado:
    st.session_state.tema_seleccionado = tema_elegido
    st.rerun()

st.sidebar.caption("Datos guardados en tu computadora")
st.sidebar.caption(f"Base de datos: {DB_PATH}")

# ============================================
# PÁGINA: DASHBOARD
# ============================================

if pagina == "📊 Dashboard":
    st.header("📊 Resumen General")
    
    resumen = obtener_resumen_financiero()
    
    # Tarjetas de métricas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Ingresos Totales", f"${resumen['total_ingresos']:,.2f}")
    with col2:
        st.metric("Gastos Totales", f"${resumen['total_gastos']:,.2f}")
    with col3:
        st.metric("Ahorro Neto", f"${resumen['ahorro_neto']:,.2f}", 
                  delta=f"{'Positivo' if resumen['ahorro_neto'] >= 0 else '¡Cuidado!'}")
    with col4:
        st.metric("Total Invertido", f"${resumen['total_inversiones']:,.2f}")
    
    # Nuevo: Patrimonio actual desde las cuentas
    st.subheader("Patrimonio Actual (según tus cuentas)")
    df_patrimonio = obtener_cuentas_con_saldo()
    if not df_patrimonio.empty:
        activos = df_patrimonio[df_patrimonio['tipo'] != 'Crédito']['saldo_actual'].sum()
        deudas = df_patrimonio[df_patrimonio['tipo'] == 'Crédito']['saldo_actual'].sum()
        neto = activos + deudas
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Activos (lo que tienes)", f"${activos:,.2f}")
        c2.metric("Deudas (tarjetas de crédito)", f"${abs(deudas):,.2f}" if deudas < 0 else "$0")
        c3.metric("Patrimonio Neto", f"${neto:,.2f}")
    else:
        st.info("Crea cuentas en la sección 'Mis Cuentas' para ver tu patrimonio.")
    
    st.divider()
    
    # === GRÁFICOS DEL DASHBOARD ===
    st.subheader("Visualizaciones")
    
    col_g1, col_g2 = st.columns(2)
    
    # Gráfico de pastel: Gastos por categoría
    with col_g1:
        df_gastos_pie = obtener_dataframe("""
            SELECT categoria, SUM(monto) as total 
            FROM gastos 
            GROUP BY categoria 
            ORDER BY total DESC
        """)
        
        if not df_gastos_pie.empty:
            fig_pie = px.pie(
                df_gastos_pie, 
                values='total', 
                names='categoria',
                title="Gastos por Categoría (todo el tiempo)",
                hole=0.4
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie.update_layout(template="finanzas_profesional")
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("Agrega gastos para ver el gráfico de categorías.")
    
    # Gráfico de barras simple: Ingresos vs Gastos totales
    with col_g2:
        resumen = obtener_resumen_financiero()
        df_bar = pd.DataFrame({
            'Tipo': ['Ingresos', 'Gastos', 'Ahorro Neto'],
            'Monto': [
                resumen['total_ingresos'], 
                resumen['total_gastos'], 
                resumen['ahorro_neto']
            ]
        })
        
        fig_bar = px.bar(
            df_bar, 
            x='Tipo', 
            y='Monto',
            title="Resumen Financiero Acumulado",
            color='Tipo',
            color_discrete_map={
                'Ingresos': '#22c55e',
                'Gastos': '#ef4444',
                'Ahorro Neto': '#6366f1'
            }
        )
        fig_bar.update_layout(template="finanzas_profesional")
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # === NUEVO GRÁFICO: Tendencia mensual de ahorro ===
    df_tendencia = obtener_ahorro_mensual_historico()
    if not df_tendencia.empty:
        df_tendencia = df_tendencia.sort_values('mes')
        fig_line = px.line(
            df_tendencia, 
            x='mes', 
            y='ahorro',
            markers=True,
            title="Tendencia de Ahorro Mensual (tu comportamiento real)",
            labels={'mes': 'Mes', 'ahorro': 'Ahorro Neto ($)'}
        )
        fig_line.add_hline(y=0, line_dash="dash", line_color="#475569")
        fig_line.update_layout(height=320, template="finanzas_profesional")
        st.plotly_chart(fig_line, use_container_width=True)
    
    # Mostrar últimos movimientos
    st.subheader("Últimos 5 movimientos")
    
    # Combinamos ingresos y gastos recientes (versión simple)
    df_ing = obtener_dataframe("""
        SELECT fecha, 'Ingreso' as tipo, descripcion, categoria, monto 
        FROM ingresos ORDER BY fecha DESC LIMIT 5
    """)
    df_gas = obtener_dataframe("""
        SELECT fecha, 'Gasto' as tipo, descripcion, categoria, monto 
        FROM gastos ORDER BY fecha DESC LIMIT 5
    """)
    
    if not df_ing.empty or not df_gas.empty:
        # Unimos y ordenamos
        df_ing['signo'] = '+'
        df_gas['signo'] = '-'
        df_todos = pd.concat([df_ing, df_gas], ignore_index=True)
        df_todos = df_todos.sort_values('fecha', ascending=False).head(5)
        
        st.dataframe(
            df_todos[['fecha', 'tipo', 'descripcion', 'categoria', 'monto']],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.warning("Aún no tienes movimientos registrados. ¡Empieza agregando tu primer ingreso o gasto!")

# ============================================
# PÁGINA: INGRESOS
# ============================================

elif pagina == "💵 Ingresos":
    st.header("💵 Registro de Ingresos")
    st.caption("Registra de dónde viene el dinero y **a qué cuenta entra**.")
    
    # Obtener cuentas para el selector
    df_cuentas = obtener_todas_cuentas()
    opciones_cuentas = {row['nombre']: int(row['id']) for _, row in df_cuentas.iterrows()} if not df_cuentas.empty else {}
    
    with st.form("form_ingreso", clear_on_submit=True):
        st.subheader("Agregar nuevo ingreso")
        
        col1, col2 = st.columns(2)
        with col1:
            fecha_ing = st.date_input("Fecha", value=date.today())
            categoria_ing = st.selectbox("Categoría", CATEGORIAS_INGRESOS)
        with col2:
            monto_ing = st.number_input("Monto ($)", min_value=0.01, step=10.0, value=1000.0)
            descripcion_ing = st.text_input("Descripción (ej: Pago de nómina)")
        
        # Nueva selección de cuenta
        cuenta_destino = st.selectbox(
            "Cuenta destino (¿dónde entra este dinero?)",
            options=list(opciones_cuentas.keys()) if opciones_cuentas else ["(Sin cuentas aún)"],
            index=0
        )
        
        notas_ing = st.text_area("Notas (opcional)", height=80)
        
        submitted = st.form_submit_button("✅ Guardar Ingreso", use_container_width=True)
        
        if submitted:
            cuenta_id = opciones_cuentas.get(cuenta_destino)
            
            query = """
                INSERT INTO ingresos (fecha, descripcion, categoria, monto, notas, cuenta_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            ejecutar_query(query, (
                fecha_ing.isoformat(),
                descripcion_ing or "Sin descripción",
                categoria_ing,
                monto_ing,
                notas_ing,
                cuenta_id
            ))
            st.success("¡Ingreso guardado correctamente!")
            st.rerun()
    
    st.divider()
    
    # Historial de ingresos (mejorado con nombre de cuenta)
    st.subheader("Historial de Ingresos")
    
    df_ingresos = obtener_dataframe("""
        SELECT i.id, i.fecha, i.descripcion, i.categoria, i.monto, i.notas, 
               COALESCE(c.nombre, 'Sin cuenta') as cuenta
        FROM ingresos i
        LEFT JOIN cuentas c ON i.cuenta_id = c.id
        ORDER BY i.fecha DESC
    """)
    
    if not df_ingresos.empty:
        df_ingresos['monto'] = df_ingresos['monto'].apply(lambda x: f"${x:,.2f}")
        st.dataframe(df_ingresos, use_container_width=True, hide_index=True)
        
        total = obtener_dataframe("SELECT SUM(monto) as t FROM ingresos").iloc[0]['t']
        st.caption(f"**Total de ingresos registrados:** ${total:,.2f}")
    else:
        st.info("No hay ingresos registrados todavía.")

# ============================================
# PÁGINA: GASTOS
# ============================================

elif pagina == "🧾 Gastos":
    st.header("🧾 Registro de Gastos")
    st.caption("Registra el gasto y **de qué cuenta sale el dinero**.")
    
    df_cuentas = obtener_todas_cuentas()
    opciones_cuentas = {row['nombre']: int(row['id']) for _, row in df_cuentas.iterrows()} if not df_cuentas.empty else {}
    
    with st.form("form_gasto", clear_on_submit=True):
        st.subheader("Agregar nuevo gasto")
        
        col1, col2 = st.columns(2)
        with col1:
            fecha_gas = st.date_input("Fecha", value=date.today())
            categoria_gas = st.selectbox("Categoría", CATEGORIAS_GASTOS)
        with col2:
            monto_gas = st.number_input("Monto ($)", min_value=0.01, step=5.0, value=100.0)
            descripcion_gas = st.text_input("Descripción (ej: Supermercado)")
        
        # Nueva selección de cuenta
        cuenta_origen = st.selectbox(
            "Cuenta de origen (¿de qué cuenta sale el dinero?)",
            options=list(opciones_cuentas.keys()) if opciones_cuentas else ["(Sin cuentas aún)"],
            index=0
        )
        
        notas_gas = st.text_area("Notas (opcional)", height=80)
        
        submitted = st.form_submit_button("✅ Guardar Gasto", use_container_width=True)
        
        if submitted:
            cuenta_id = opciones_cuentas.get(cuenta_origen)
            
            query = """
                INSERT INTO gastos (fecha, descripcion, categoria, monto, notas, cuenta_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            ejecutar_query(query, (
                fecha_gas.isoformat(),
                descripcion_gas or "Sin descripción",
                categoria_gas,
                monto_gas,
                notas_gas,
                cuenta_id
            ))
            st.success("¡Gasto guardado correctamente!")
            st.rerun()
    
    st.divider()
    
    st.subheader("Historial de Gastos")
    
    df_gastos = obtener_dataframe("""
        SELECT g.id, g.fecha, g.descripcion, g.categoria, g.monto, g.notas,
               COALESCE(c.nombre, 'Sin cuenta') as cuenta
        FROM gastos g
        LEFT JOIN cuentas c ON g.cuenta_id = c.id
        ORDER BY g.fecha DESC
    """)
    
    if not df_gastos.empty:
        df_gastos['monto'] = df_gastos['monto'].apply(lambda x: f"${x:,.2f}")
        st.dataframe(df_gastos, use_container_width=True, hide_index=True)
        
        total = obtener_dataframe("SELECT SUM(monto) as t FROM gastos").iloc[0]['t']
        st.caption(f"**Total de gastos registrados:** ${total:,.2f}")
    else:
        st.info("No hay gastos registrados todavía.")

# ============================================
# PÁGINA: INVERSIONES
# ============================================

elif pagina == "📈 Inversiones":
    st.header("📈 Registro de Inversiones")
    st.caption("Registra cada vez que mueves dinero **desde una de tus cuentas** hacia una inversión.")
    
    df_cuentas = obtener_todas_cuentas()
    opciones_cuentas = {row['nombre']: int(row['id']) for _, row in df_cuentas.iterrows()} if not df_cuentas.empty else {}
    
    with st.form("form_inversion", clear_on_submit=True):
        st.subheader("Agregar nueva aportación a inversión")
        
        col1, col2 = st.columns(2)
        with col1:
            fecha_inv = st.date_input("Fecha de la aportación", value=date.today())
            nombre_inv = st.text_input("Nombre (ej: ETF VOO, Bitcoin, etc.)")
            tipo_inv = st.selectbox("Tipo de inversión", CATEGORIAS_INVERSIONES)
        with col2:
            monto_inv = st.number_input("Monto aportado ($)", min_value=0.01, step=50.0, value=500.0)
            rendimiento_inv = st.number_input("Rendimiento esperado anual (%) - opcional", 
                                              min_value=0.0, max_value=100.0, value=8.0, step=0.5)
        
        # Cuenta de origen
        cuenta_origen_inv = st.selectbox(
            "Cuenta de origen (¿de qué cuenta sale el dinero para invertir?)",
            options=list(opciones_cuentas.keys()) if opciones_cuentas else ["(Sin cuentas aún)"],
            index=0
        )
        
        notas_inv = st.text_area("Notas (opcional)", height=80)
        
        submitted = st.form_submit_button("✅ Guardar Aportación", use_container_width=True)
        
        if submitted:
            cuenta_id = opciones_cuentas.get(cuenta_origen_inv)
            
            query = """
                INSERT INTO inversiones (fecha, nombre, tipo, monto, rendimiento_esperado, notas, cuenta_origen_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            ejecutar_query(query, (
                fecha_inv.isoformat(),
                nombre_inv or "Sin nombre",
                tipo_inv,
                monto_inv,
                rendimiento_inv if rendimiento_inv > 0 else None,
                notas_inv,
                cuenta_id
            ))
            st.success("¡Aportación a inversión guardada!")
            st.rerun()
    
    st.divider()
    
    st.subheader("Mis Aportaciones a Inversiones")
    
    df_inv = obtener_dataframe("""
        SELECT i.id, i.fecha, i.nombre, i.tipo, i.monto, i.rendimiento_esperado, i.notas,
               COALESCE(c.nombre, 'Sin cuenta') as cuenta_origen
        FROM inversiones i
        LEFT JOIN cuentas c ON i.cuenta_origen_id = c.id
        ORDER BY i.fecha DESC
    """)
    
    if not df_inv.empty:
        df_inv_display = df_inv.copy()
        df_inv_display['monto'] = df_inv_display['monto'].apply(lambda x: f"${x:,.2f}")
        df_inv_display['rendimiento_esperado'] = df_inv_display['rendimiento_esperado'].apply(
            lambda x: f"{x:.1f}%" if pd.notna(x) else "—"
        )
        st.dataframe(df_inv_display, use_container_width=True, hide_index=True)
        
        total_inv = obtener_dataframe("SELECT SUM(monto) as t FROM inversiones").iloc[0]['t']
        st.caption(f"**Total invertido hasta ahora:** ${total_inv:,.2f}")
    else:
        st.info("Todavía no has registrado ninguna inversión.")

# ============================================
# PÁGINA: MIS CUENTAS (NUEVA - Principal para el usuario)
# ============================================

elif pagina == "💳 Mis Cuentas":
    st.header("💳 Mis Cuentas y Patrimonio")
    st.caption("Aquí ves el saldo real de tus cuentas. **Reconciliación =** Decirle a la app cuál es tu saldo **exacto hoy** según tu banco. Esto hace que todo (incluyendo proyecciones) sea mucho más preciso.")
    
    # Obtener cuentas con saldos
    df_cuentas = obtener_cuentas_con_saldo()
    
    # ============================================
    # SECCIÓN DE RECONCILIACIÓN RÁPIDA (NUEVA Y MUY ÚTIL)
    # ============================================
    if not df_cuentas.empty:
        with st.container(border=True):
            st.subheader("🔄 Reconciliación Rápida")
            st.write("Actualiza aquí los saldos **reales** de todas tus cuentas de una sola vez (recomendado cada 7-15 días).")
            
            with st.form("form_reconciliacion_masiva"):
                saldos_actuales = {}
                
                for _, cuenta in df_cuentas.iterrows():
                    cid = int(cuenta['id'])
                    nombre = cuenta['nombre']
                    tipo = cuenta['tipo']
                    saldo_actual = cuenta['saldo_actual']
                    
                    # Etiqueta inteligente según tipo de cuenta
                    if tipo == "Crédito":
                        label = f"{nombre} (Deuda actual)"
                        default = abs(saldo_actual) if saldo_actual < 0 else 0.0
                    else:
                        label = f"{nombre} (Saldo actual)"
                        default = saldo_actual
                    
                    saldos_actuales[cid] = st.number_input(
                        label, 
                        value=float(default), 
                        step=100.0, 
                        key=f"masivo_{cid}"
                    )
                
                submitted = st.form_submit_button("💾 Guardar Saldos Reales de Todas las Cuentas", type="primary", use_container_width=True)
                
                if submitted:
                    hoy = date.today().isoformat()
                    for cid, nuevo_saldo in saldos_actuales.items():
                        # Para crédito guardamos como negativo internamente
                        cuenta_info = df_cuentas[df_cuentas['id'] == cid].iloc[0]
                        if cuenta_info['tipo'] == "Crédito":
                            nuevo_saldo = -abs(nuevo_saldo)
                        
                        actualizar_saldo_reportado(cid, nuevo_saldo, hoy)
                    
                    st.success("¡Excelente! Todas las cuentas han sido reconciliadas con los saldos reales.")
                    st.rerun()
            
            # Resumen de reconciliación
            reconciliadas = int(df_cuentas['reconciliado'].sum()) if 'reconciliado' in df_cuentas.columns else 0
            total = len(df_cuentas)
            if reconciliadas > 0:
                st.caption(f"✅ {reconciliadas} de {total} cuentas están reconciliadas con saldos reales.")
            else:
                st.caption("Aún no has reconciliado ninguna cuenta. Es muy recomendable hacerlo.")
    
    st.divider()
    
    if df_cuentas.empty:
        st.warning("No tienes cuentas creadas. Se crearon algunas por defecto.")
    else:
        # === RESUMEN DE PATRIMONIO ===
        st.subheader("Resumen de tu Patrimonio")
        
        # Separar por tipo
        activos = df_cuentas[df_cuentas['tipo'] != 'Crédito']['saldo_actual'].sum()
        deudas = df_cuentas[df_cuentas['tipo'] == 'Crédito']['saldo_actual'].sum()   # suele ser negativo
        patrimonio_neto = activos + deudas   # deudas ya es negativo
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total en Activos", f"${activos:,.2f}")
        col2.metric("Deuda Total (Tarjetas de Crédito)", f"${abs(deudas):,.2f}" if deudas < 0 else "$0.00")
        col3.metric("Patrimonio Neto", f"${patrimonio_neto:,.2f}", 
                    delta="Saludable" if patrimonio_neto >= 0 else "¡Cuidado con las deudas!")
        
        st.divider()
        
        # === LISTADO DETALLADO DE CUENTAS ===
        st.subheader("Detalle por Cuenta")
        
        for _, cuenta in df_cuentas.iterrows():
            cid = int(cuenta['id'])
            nombre = cuenta['nombre']
            tipo = cuenta['tipo']
            inicial = cuenta['saldo_inicial']
            saldo = cuenta['saldo_actual']
            
            with st.container(border=True):
                col_nom, col_tipo, col_saldo = st.columns([3, 1.5, 2])
                
                with col_nom:
                    st.markdown(f"**{nombre}**")
                with col_tipo:
                    st.caption(f"Tipo: {tipo}")
                with col_saldo:
                    info = obtener_info_reconciliacion(cid)
                    if info["tiene_reconciliacion"]:
                        st.metric("Saldo actual (reconciliado)", f"${saldo:,.2f}", 
                                  delta=f"Reportado el {info['fecha']}")
                    else:
                        st.metric("Saldo actual (calculado)", f"${saldo:,.2f}")
                
                # Opciones de edición y reconciliación
                with st.expander(f"⚙️ Editar y Reconciliar {nombre}", expanded=False):
                    
                    # === SECCIÓN DE RECONCILIACIÓN (LO MÁS IMPORTANTE) ===
                    st.markdown("#### 💰 Reconciliación de Saldo Real")
                    st.caption("Ingresa aquí el saldo **exacto** que tienes hoy en esta cuenta (según tu banco o app). La aplicación usará este valor como base a partir de ahora.")
                    
                    info_recon = obtener_info_reconciliacion(cid)
                    
                    if info_recon["tiene_reconciliacion"]:
                        st.success(f"Última reconciliación: **{info_recon['fecha']}** — Saldo reportado: **${info_recon['saldo_reportado']:,.2f}**")
                    
                    col_rec1, col_rec2 = st.columns([2, 1])
                    with col_rec1:
                        nuevo_saldo_reportado = st.number_input(
                            "Saldo real actual de esta cuenta",
                            value=float(saldo),
                            step=100.0,
                            key=f"recon_{cid}",
                            help="Pon aquí el saldo que ves hoy en tu banco o aplicación"
                        )
                    with col_rec2:
                        st.write("")
                        st.write("")
                        if st.button("✅ Guardar Saldo Actual", key=f"guardar_saldo_{cid}", type="primary"):
                            actualizar_saldo_reportado(cid, nuevo_saldo_reportado)
                            st.success("¡Saldo actualizado correctamente!")
                            st.rerun()
                    
                    if info_recon["tiene_reconciliacion"]:
                        if st.button("Borrar reconciliación (volver a cálculo automático)", key=f"limpiar_{cid}"):
                            limpiar_saldo_reportado(cid)
                            st.info("Se eliminó la reconciliación. Ahora se calcula desde el saldo inicial.")
                            st.rerun()
                    
                    st.divider()
                    
                    # === EDICIÓN BÁSICA DE LA CUENTA ===
                    st.markdown("#### Configuración de la cuenta")
                    
                    nuevo_nombre = st.text_input("Nombre", value=nombre, key=f"nom_{cid}")
                    nuevo_tipo = st.selectbox("Tipo", TIPOS_CUENTA, 
                                              index=TIPOS_CUENTA.index(tipo) if tipo in TIPOS_CUENTA else 0, 
                                              key=f"tipo_{cid}")
                    nuevo_inicial = st.number_input("Saldo inicial (solo si no usas reconciliación)", 
                                                   value=float(inicial), step=100.0, key=f"inicial_{cid}")
                    nuevas_notas = st.text_area("Notas", value=cuenta['notas'] or "", key=f"notas_{cid}")
                    
                    col_btn1, col_btn2 = st.columns(2)
                    with col_btn1:
                        if st.button("Guardar cambios básicos", key=f"guardar_{cid}"):
                            actualizar_cuenta(cid, nuevo_nombre, nuevo_tipo, nuevo_inicial, nuevas_notas)
                            st.success("Cuenta actualizada")
                            st.rerun()
                    with col_btn2:
                        if st.button("Eliminar cuenta", key=f"eliminar_{cid}"):
                            if eliminar_cuenta(cid):
                                st.success("Cuenta eliminada")
                                st.rerun()
                            else:
                                st.error("No se puede eliminar: tiene movimientos registrados.")
        
        st.divider()
        
        # === CREAR NUEVA CUENTA ===
        with st.expander("➕ Agregar nueva cuenta"):
            with st.form("form_nueva_cuenta"):
                col1, col2 = st.columns(2)
                with col1:
                    nombre_nueva = st.text_input("Nombre de la cuenta", placeholder="BBVA Nómina, Nu, Cetes...")
                    tipo_nueva = st.selectbox("Tipo de cuenta", TIPOS_CUENTA)
                with col2:
                    saldo_inicial_nuevo = st.number_input("Saldo inicial (opcional)", value=0.0, step=100.0)
                    notas_nueva = st.text_input("Notas (opcional)")
                
                if st.form_submit_button("Crear Cuenta"):
                    if nombre_nueva.strip():
                        crear_cuenta(nombre_nueva.strip(), tipo_nueva, saldo_inicial_nuevo, notas_nueva)
                        st.success(f"Cuenta '{nombre_nueva}' creada correctamente")
                        st.rerun()
                    else:
                        st.error("El nombre es obligatorio")

# ============================================
# PÁGINA: PRESUPUESTO
# ============================================

elif pagina == "🎯 Presupuesto":
    st.header("🎯 Planificador de Presupuestos")
    st.caption("Aquí puedes **planear tus gastos con hasta 18 meses de anticipación**. Ideal para proyectar tu ahorro e inversiones futuras.")
    
    # ============================================
    # SELECTOR DE MES MEJORADO (pasado + mucho futuro)
    # ============================================
    lista_meses = generar_lista_meses(meses_futuros=18, meses_pasados=6)
    
    # Crear opciones bonitas para el usuario
    opciones_legibles = {formatear_mes_legible(m): m for m in lista_meses}
    opciones_mostrar = list(opciones_legibles.keys())
    
    # Preseleccionar el mes actual si está disponible
    mes_actual = obtener_mes_actual()
    indice_actual = 0
    for i, m in enumerate(lista_meses):
        if m == mes_actual:
            indice_actual = i
            break
    
    mes_legible = st.selectbox(
        "Selecciona el mes que quieres planear o revisar",
        options=opciones_mostrar,
        index=indice_actual,
        help="Puedes elegir meses hasta 18 meses en el futuro para planear con anticipación"
    )
    
    mes_seleccionado = opciones_legibles[mes_legible]
    
    # Obtener datos
    df_gastado = obtener_gastos_del_mes(mes_seleccionado)
    df_presupuesto = obtener_presupuesto_del_mes(mes_seleccionado)
    
    es_futuro = mes_seleccionado > mes_actual
    
    if es_futuro:
        st.success(f"📅 Estás planeando un mes **futuro** ({mes_legible}). ¡Excelente para proyectar tu ahorro!")
    else:
        st.info(f"Estás viendo un mes pasado o actual ({mes_legible}).")
    
    st.subheader(f"Presupuesto para {mes_legible}")
    
    # ============================================
    # FORMULARIO DE PRESUPUESTOS
    # ============================================
    with st.expander("✏️ Definir o modificar mis presupuestos para este mes", expanded=True):
        st.write("Ingresa cuánto quieres gastar como máximo en cada categoría:")
        
        with st.form("form_presupuestos"):
            presupuestos_nuevos = {}
            
            cols = st.columns(2)
            for i, cat in enumerate(CATEGORIAS_GASTOS):
                col = cols[i % 2]
                with col:
                    existente = 0.0
                    if not df_presupuesto.empty:
                        match = df_presupuesto[df_presupuesto['categoria'] == cat]
                        if not match.empty:
                            existente = float(match.iloc[0]['monto_presupuestado'])
                    
                    valor = st.number_input(
                        f"{cat}", 
                        min_value=0.0, 
                        step=50.0, 
                        value=existente if existente > 0 else 300.0,
                        key=f"pres_{cat}"
                    )
                    presupuestos_nuevos[cat] = valor
            
            if st.form_submit_button("💾 Guardar Presupuestos de este Mes", use_container_width=True):
                for cat, monto in presupuestos_nuevos.items():
                    if monto > 0:
                        guardar_presupuesto(mes_seleccionado, cat, monto)
                st.success("¡Presupuestos guardados correctamente!")
                st.rerun()
    
    st.divider()
    
    # ============================================
    # HERRAMIENTA DE PLANIFICACIÓN HACIA ADELANTE (NUEVA)
    # ============================================
    with st.expander("🚀 Copiar estos presupuestos a meses futuros (muy útil para planear)", expanded=False):
        st.write("Ahorra tiempo copiando los presupuestos que acabas de definir a varios meses adelante.")
        
        col_a, col_b = st.columns(2)
        with col_a:
            meses_a_copiar = st.slider("¿A cuántos meses siguientes quieres copiar estos presupuestos?", 
                                       1, 12, 3)
        with col_b:
            st.write("")
            if st.button(f"📋 Copiar presupuestos a los próximos {meses_a_copiar} meses", type="primary"):
                # Generar los siguientes N meses
                idx_actual = lista_meses.index(mes_seleccionado)
                meses_destino = lista_meses[idx_actual+1 : idx_actual+1+meses_a_copiar]
                
                presupuestos_actuales = obtener_presupuesto_del_mes(mes_seleccionado)
                
                if presupuestos_actuales.empty:
                    st.error("Primero define algunos presupuestos para este mes antes de copiar.")
                else:
                    contador = 0
                    for mes_dest in meses_destino:
                        for _, row in presupuestos_actuales.iterrows():
                            guardar_presupuesto(mes_dest, row['categoria'], row['monto_presupuestado'])
                            contador += 1
                    st.success(f"¡Listo! Se copiaron {contador} presupuestos a {len(meses_destino)} meses futuros.")
                    st.rerun()
    
    st.divider()
    
    # ============================================
    # COMPARATIVA PRESUPUESTO VS REAL
    # ============================================
    st.subheader("📊 Comparativa de este mes")
    
    if not df_presupuesto.empty:
        comparativa = df_presupuesto.merge(
            df_gastado, 
            on='categoria', 
            how='left'
        )
        comparativa['gastado'] = comparativa['gastado'].fillna(0.0)
        comparativa['diferencia'] = comparativa['monto_presupuestado'] - comparativa['gastado']
        comparativa['porcentaje_usado'] = (
            comparativa['gastado'] / comparativa['monto_presupuestado'] * 100
        ).round(1)
        
        comparativa = comparativa.sort_values('diferencia', ascending=False)
        
        display_df = comparativa.copy()
        display_df['monto_presupuestado'] = display_df['monto_presupuestado'].apply(lambda x: f"${x:,.0f}")
        display_df['gastado'] = display_df['gastado'].apply(lambda x: f"${x:,.0f}")
        display_df['diferencia'] = display_df['diferencia'].apply(
            lambda x: f"+${x:,.0f}" if x >= 0 else f"-${abs(x):,.0f}"
        )
        display_df['porcentaje_usado'] = display_df['porcentaje_usado'].apply(lambda x: f"{x}%")
        
        display_df = display_df.rename(columns={
            'categoria': 'Categoría',
            'monto_presupuestado': 'Presupuestado',
            'gastado': 'Real Gastado',
            'diferencia': 'Te sobra / (te faltó)',
            'porcentaje_usado': '% Usado'
        })
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        total_pres = comparativa['monto_presupuestado'].sum()
        total_real = comparativa['gastado'].sum()
        ahorro_presupuesto = total_pres - total_real
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total presupuestado", f"${total_pres:,.0f}")
        col2.metric("Total gastado", f"${total_real:,.0f}")
        col3.metric("Diferencia (ahorro planificado)", f"${ahorro_presupuesto:,.0f}", 
                   delta="Bien hecho" if ahorro_presupuesto >= 0 else "Te pasaste")
        
        fig = go.Figure()
        fig.add_bar(x=comparativa['categoria'], y=comparativa['monto_presupuestado'],
                    name='Presupuestado', marker_color='#6366f1')
        fig.add_bar(x=comparativa['categoria'], y=comparativa['gastado'],
                    name='Real Gastado', marker_color='#f59e0b')
        fig.update_layout(
            barmode='group',
            title=f"Presupuesto vs Realidad - {mes_legible}",
            xaxis_title="Categoría",
            yaxis_title="Monto ($)",
            height=400,
            template="finanzas_profesional"   # Usamos nuestro tema profesional
        )
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.warning("Aún no has definido presupuestos para este mes.")
        st.info("Usa el formulario de arriba para empezar a planear.")
    
    st.divider()
    
    # ============================================
    # VISTA DE PLANIFICACIÓN A 12 MESES (NUEVA Y ÚTIL)
    # ============================================
    st.subheader("📆 Tu Plan de Gastos a 12 Meses (Vista Rápida)")
    st.caption("Esto te ayuda a ver cuánto estás planeando gastar en total durante el próximo año.")
    
    idx_actual = lista_meses.index(mes_seleccionado)
    proximos_12 = lista_meses[idx_actual: idx_actual+12]
    
    datos_planificacion = []
    for mes in proximos_12:
        pres_mes = obtener_presupuesto_del_mes(mes)
        total_mes = pres_mes['monto_presupuestado'].sum() if not pres_mes.empty else 0
        datos_planificacion.append({
            "Mes": formatear_mes_legible(mes),
            "Presupuestado": total_mes
        })
    
    df_plan = pd.DataFrame(datos_planificacion)
    
    if df_plan['Presupuestado'].sum() > 0:
        st.dataframe(
            df_plan.style.format({"Presupuestado": "${:,.0f}"}),
            use_container_width=True,
            hide_index=True
        )
        
        total_anual_planificado = df_plan['Presupuestado'].sum()
        st.metric("Total presupuestado para los próximos 12 meses", f"${total_anual_planificado:,.0f}")
        
        # Gráfico profesional de planificación anual
        fig_plan = px.bar(
            df_plan, 
            x="Mes", 
            y="Presupuestado",
            title="Presupuesto planeado por mes (próximos 12 meses)",
            color="Presupuestado",
            color_continuous_scale=["#6366f1", "#22c55e"]  # Indigo a Verde (más profesional)
        )
        fig_plan.update_layout(template="finanzas_profesional")
        st.plotly_chart(fig_plan, use_container_width=True)
    else:
        st.info("Aún no has definido presupuestos en los próximos meses. Empieza a planear y aquí verás tu proyección anual.")

# ============================================
# PÁGINA: METAS DE AHORRO (NUEVA)
# ============================================

elif pagina == "🏆 Metas de Ahorro":
    st.header("🏆 Metas de Ahorro e Inversión")
    st.caption("Define objetivos claros (casa, viaje, emergencia, retiro...) y sigue tu progreso real.")
    
    # --- CREAR NUEVA META ---
    with st.expander("➕ Crear nueva meta", expanded=False):
        with st.form("form_nueva_meta"):
            col1, col2 = st.columns(2)
            with col1:
                nombre_meta = st.text_input("Nombre de la meta", placeholder="Fondo de emergencia, Viaje a Europa...")
                monto_obj = st.number_input("Monto objetivo ($)", min_value=100.0, step=500.0, value=50000.0)
            with col2:
                fecha_limite = st.date_input("Fecha límite (opcional)", value=None)
                notas_meta = st.text_area("Notas / Por qué es importante para ti", height=80)
            
            if st.form_submit_button("Crear Meta", use_container_width=True):
                if nombre_meta.strip():
                    crear_meta(
                        nombre_meta.strip(),
                        monto_obj,
                        fecha_limite.isoformat() if fecha_limite else None,
                        notas_meta
                    )
                    st.success(f"¡Meta '{nombre_meta}' creada!")
                    st.rerun()
                else:
                    st.error("El nombre de la meta es obligatorio")
    
    st.divider()
    
    # --- LISTADO Y PROGRESO DE METAS ---
    st.subheader("Mis Metas Actuales")
    
    df_metas = obtener_todas_metas()
    
    if df_metas.empty:
        st.info("Todavía no tienes metas. ¡Crea tu primera arriba! Ejemplos: Fondo de emergencia (3-6 meses de gastos), Viaje, Enganche de casa, Jubilación anticipada.")
    else:
        for _, meta in df_metas.iterrows():
            meta_id = int(meta['id'])
            nombre = meta['nombre']
            objetivo = float(meta['monto_objetivo'])
            acumulado = float(meta['monto_acumulado'] or 0)
            fecha = meta['fecha_objetivo']
            notas = meta['notas'] or ""
            
            progreso = min(acumulado / objetivo, 1.0) if objetivo > 0 else 0
            restante = max(objetivo - acumulado, 0)
            
            # Calcular meses restantes si hay fecha
            meses_restantes = None
            if fecha:
                try:
                    fecha_dt = datetime.strptime(fecha, "%Y-%m-%d").date()
                    meses_restantes = (fecha_dt.year - date.today().year) * 12 + (fecha_dt.month - date.today().month)
                    meses_restantes = max(meses_restantes, 0)
                except:
                    pass
            
            # Tarjeta visual de la meta
            with st.container(border=True):
                col_titulo, col_progreso = st.columns([3, 1])
                
                with col_titulo:
                    st.markdown(f"### {nombre}")
                    if fecha:
                        st.caption(f"📅 Fecha límite: {fecha}" + (f"  •  ⏳ {meses_restantes} meses restantes" if meses_restantes is not None else ""))
                    else:
                        st.caption("Sin fecha límite definida")
                
                with col_progreso:
                    st.metric("Progreso", f"{progreso*100:.0f}%")
                
                # Barra de progreso bonita
                st.progress(progreso, text=f"${acumulado:,.0f} de ${objetivo:,.0f}")
                
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    nuevo_monto = st.number_input(
                        "Actualizar monto ahorrado",
                        min_value=0.0,
                        step=100.0,
                        value=acumulado,
                        key=f"meta_{meta_id}",
                        label_visibility="collapsed"
                    )
                
                with col2:
                    if st.button("💾 Guardar avance", key=f"guardar_{meta_id}"):
                        actualizar_monto_meta(meta_id, nuevo_monto)
                        st.success("Progreso actualizado")
                        st.rerun()
                
                with col3:
                    if st.button("🗑️", key=f"eliminar_{meta_id}", help="Eliminar meta"):
                        eliminar_meta(meta_id)
                        st.rerun()
                
                if notas:
                    st.caption(f"💭 {notas}")
                
                # Sugerencia automática de ahorro mensual necesario
                if meses_restantes and meses_restantes > 0 and restante > 0:
                    ahorro_necesario = round(restante / meses_restantes, 0)
                    st.caption(f"💡 Para alcanzarla necesitas ahorrar aprox. **${ahorro_necesario:,.0f} por mes** desde ahora.")
        
        # Resumen total de metas
        st.divider()
        total_objetivo = df_metas['monto_objetivo'].sum()
        total_acumulado = df_metas['monto_acumulado'].fillna(0).sum()
        st.caption(f"**Total de todas tus metas:** ${total_acumulado:,.0f} ahorrados de ${total_objetivo:,.0f} objetivo")

# ============================================
# PÁGINA: PROYECCIONES
# ============================================

elif pagina == "🔮 Proyecciones":
    st.header("🔮 Proyecciones Inteligentes de Inversión")
    st.caption("Usamos tus datos reales para hacer proyecciones mucho más precisas.")
    
    # === DATOS REALES DEL USUARIO ===
    st.subheader("📈 Tu comportamiento real de ahorro")
    
    df_ahorro_mes = obtener_ahorro_mensual_historico()
    ahorro_promedio_3 = calcular_ahorro_promedio_real(3)
    ahorro_promedio_6 = calcular_ahorro_promedio_real(6)
    ahorro_promedio_total = calcular_ahorro_promedio_real(999)  # todo el histórico
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Promedio últimos 3 meses", f"${ahorro_promedio_3:,.0f}/mes")
    col2.metric("Promedio últimos 6 meses", f"${ahorro_promedio_6:,.0f}/mes")
    col3.metric("Promedio histórico total", f"${ahorro_promedio_total:,.0f}/mes")
    
    # Gráfico de ahorro mensual real (profesional)
    if not df_ahorro_mes.empty:
        df_ahorro_mes = df_ahorro_mes.sort_values('mes')
        fig_ahorro = px.bar(
            df_ahorro_mes, 
            x='mes', 
            y='ahorro',
            title="Ahorro neto por mes (Ingresos - Gastos reales)",
            color='ahorro',
            color_continuous_scale=["#ef4444", "#f59e0b", "#22c55e"],  # Rojo → Ámbar → Verde
            labels={'mes': 'Mes', 'ahorro': 'Ahorro ($)'}
        )
        fig_ahorro.add_hline(y=0, line_dash="dash", line_color="#475569")
        fig_ahorro.update_layout(template="finanzas_profesional")
        st.plotly_chart(fig_ahorro, use_container_width=True)
    else:
        st.info("Registra varios meses de ingresos y gastos para ver tu tendencia real de ahorro.")
    
    # Sugerencias inteligentes basadas en presupuesto
    st.subheader("🎯 Ajuste según tu cumplimiento de presupuesto")
    
    mes_actual = obtener_mes_actual()
    cumplimiento = obtener_tasa_cumplimiento_presupuesto(mes_actual)
    
    if cumplimiento is not None:
        if cumplimiento <= 90:
            factor = 1.15
            texto = "¡Excelente! Estás gastando menos de lo presupuestado. Podemos subir la proyección."
        elif cumplimiento <= 105:
            factor = 1.0
            texto = "Vas muy bien. Mantengamos la proyección conservadora."
        else:
            factor = 0.85
            texto = "Te estás pasando del presupuesto. Vamos a ser más conservadores."
        
        st.info(f"Este mes tu cumplimiento de presupuesto es **{cumplimiento}%**. {texto}")
    else:
        factor = 1.0
        st.caption("Define presupuestos en la sección 'Presupuesto' para que las proyecciones se ajusten según tu disciplina.")
    
    st.divider()
    
    # === PROYECCIONES CON DATOS REALES ===
    st.subheader("Calculadora con tus números reales")
    
    col_izq, col_der = st.columns([1, 1])
    
    with col_izq:
        st.markdown("### Opciones rápidas (basadas en ti)")
        
        capital_inicial = st.number_input("¿Cuánto tienes ya invertido/ahorrado?", min_value=0.0, step=1000.0, value=0.0)
        
        anos = st.slider("¿A cuántos años quieres proyectar?", 3, 30, 10)
        tasa = st.slider("Rendimiento anual esperado (%)", 3.0, 15.0, 8.0, 0.5)
        
        # Botones de escenarios reales
        st.markdown("**Usar mi ahorro real como base:**")
        
        c1, c2, c3 = st.columns(3)
        if c1.button("Últimos 3 meses"):
            st.session_state.aporte_real = max(ahorro_promedio_3, 100)
        if c2.button("Últimos 6 meses"):
            st.session_state.aporte_real = max(ahorro_promedio_6, 100)
        if c3.button("Histórico completo"):
            st.session_state.aporte_real = max(ahorro_promedio_total, 100)
        
        aporte_base = st.session_state.get('aporte_real', max(ahorro_promedio_6, 300))
        
        aporte_mensual = st.number_input(
            "Ahorro mensual a usar en la proyección",
            min_value=0.0, step=50.0, value=float(aporte_base)
        )
    
    with col_der:
        st.markdown("### Resultado de tu proyección personalizada")
        
        # Ajuste por cumplimiento de presupuesto
        aporte_ajustado = round(aporte_mensual * factor, 0)
        
        valor_futuro = calcular_valor_futuro(aporte_ajustado, tasa, anos, capital_inicial)
        total_aportado = capital_inicial + (aporte_ajustado * 12 * anos)
        ganancias = valor_futuro - total_aportado
        
        st.metric("En {} años tendrías".format(anos), f"${valor_futuro:,.0f}")
        st.metric("Total que habrías aportado", f"${total_aportado:,.0f}")
        st.metric("Ganancia por rendimiento", f"${ganancias:,.0f}")
        
        if factor != 1.0:
            st.caption(f"Ajustado por tu tasa de cumplimiento de presupuesto actual ({cumplimiento if cumplimiento else 'N/D'}%)")
        
        # Escenarios de sensibilidad
        st.markdown("**Escenarios de sensibilidad:**")
        for t, label in [(5, "Conservador"), (8, "Realista"), (12, "Optimista")]:
            v = calcular_valor_futuro(aporte_ajustado, t, anos, capital_inicial)
            st.write(f"- {label} ({t}%): **${v:,.0f}**")
    
    st.divider()
    
    st.caption("Las proyecciones usan **tus datos reales de ahorro**. Entre más meses registres, más precisas serán. ¡Sigue cumpliendo tu presupuesto para que las proyecciones sigan mejorando!")

# ============================================
# PÁGINA: CONFIGURACIÓN
# ============================================

elif pagina == "⚙️ Configuración":
    st.header("⚙️ Configuración y Datos")
    
    # ==========================================
    # EXPORTAR A EXCEL (NUEVO Y MUY ÚTIL)
    # ==========================================
    st.subheader("📤 Exportar mis datos a Excel")
    st.caption("Descarga un archivo .xlsx con todo tu historial. Ideal para hacer respaldos bonitos o análisis en Excel.")
    
    if st.button("📊 Generar archivo Excel con todos mis datos", type="primary", use_container_width=True):
        with st.spinner("Generando tu archivo Excel..."):
            # Crear un ExcelWriter
            output_path = DATA_DIR / f"Mis_Finanzas_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
            
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Hoja 1: Resumen
                resumen = obtener_resumen_financiero()
                df_resumen = pd.DataFrame([{
                    "Métrica": "Ingresos Totales",
                    "Monto": resumen['total_ingresos']
                }, {
                    "Métrica": "Gastos Totales",
                    "Monto": resumen['total_gastos']
                }, {
                    "Métrica": "Ahorro Neto",
                    "Monto": resumen['ahorro_neto']
                }, {
                    "Métrica": "Total Invertido",
                    "Monto": resumen['total_inversiones']
                }])
                df_resumen.to_excel(writer, sheet_name="Resumen", index=False)
                
                # Hoja 2: Ingresos
                df_ing = obtener_dataframe("SELECT * FROM ingresos ORDER BY fecha DESC")
                if not df_ing.empty:
                    df_ing.to_excel(writer, sheet_name="Ingresos", index=False)
                
                # Hoja 3: Gastos
                df_gas = obtener_dataframe("SELECT * FROM gastos ORDER BY fecha DESC")
                if not df_gas.empty:
                    df_gas.to_excel(writer, sheet_name="Gastos", index=False)
                
                # Hoja 4: Inversiones
                df_inv = obtener_dataframe("SELECT * FROM inversiones ORDER BY fecha DESC")
                if not df_inv.empty:
                    df_inv.to_excel(writer, sheet_name="Inversiones", index=False)
                
                # Hoja 5: Metas
                df_metas = obtener_dataframe("SELECT * FROM metas ORDER BY created_at")
                if not df_metas.empty:
                    df_metas.to_excel(writer, sheet_name="Metas", index=False)
                
                # Hoja 6: Presupuestos
                df_pres = obtener_dataframe("SELECT * FROM presupuestos ORDER BY mes DESC")
                if not df_pres.empty:
                    df_pres.to_excel(writer, sheet_name="Presupuestos", index=False)
            
            # Ofrecer descarga
            with open(output_path, "rb") as f:
                st.download_button(
                    label="⬇️ Descargar Excel ahora",
                    data=f,
                    file_name=output_path.name,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            st.success(f"¡Archivo generado! Se encuentra en: {output_path}")
    
    st.divider()
    
    st.subheader("Respaldo de tus datos")
    st.write("Tus datos también están guardados en este archivo de base de datos:")
    st.code(str(DB_PATH))
    
    st.warning("Para respaldo manual: copia la carpeta `data` completa a un USB o Google Drive.")
    
    st.subheader("Borrar todos los datos")
    if st.button("🗑️ ELIMINAR TODOS LOS DATOS (irreversible)", type="secondary"):
        if st.checkbox("Sí, estoy seguro de que quiero borrar todo"):
            conn = get_connection()
            conn.execute("DELETE FROM ingresos")
            conn.execute("DELETE FROM gastos")
            conn.execute("DELETE FROM inversiones")
            conn.execute("DELETE FROM presupuestos")
            conn.execute("DELETE FROM metas")
            conn.commit()
            conn.close()
            st.success("Todos los datos han sido eliminados.")
            st.rerun()

# ============================================
# PIE DE PÁGINA
# ============================================

st.divider()
st.caption("Versión actual: Metas + Proyecciones inteligentes + Exportar Excel + Gráficos bonitos")
