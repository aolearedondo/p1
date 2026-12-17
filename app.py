import math
import streamlit as st

st.set_page_config(
    page_title="Cálculo Completo Línea y Protección - REBT",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ Cálculo de Línea Eléctrica y Protección Magnetotérmica (REBT)")
st.markdown(
    "Dimensionamiento completo según **ITC-BT-19**, **ITC-BT-22** y"
    " **ITC-BT-25** (UNE-HD 60364-5-52 / UNE-EN 60898)."
)

# --- TABLAS DE REFERENCIA REBT / UNE ---
SECCIONES = [
    1.5,
    2.5,
    4.0,
    6.0,
    10.0,
    16.0,
    25.0,
    35.0,
    50.0,
    70.0,
    95.0,
    120.0,
    150.0,
    185.0,
    240.0,
]
CALIBRES_IN = [
    6,
    10,
    13,
    16,
    20,
    25,
    32,
    40,
    50,
    63,
    80,
    100,
    125,
    160,
    200,
    250,
    315,
    400,
]

# Intensidades admisibles base (A) a 30°C en aire / 20°C enterrado (UNE-HD 60364-5-52)
# Valores orientativos representativos para 2 o 3 conductores cargados
TABLA_IZ = {
    ("B1 (Empotrado/Tubo pared)", "Cu", "PVC"): {
        1.5: 15,
        2.5: 21,
        4.0: 28,
        6.0: 36,
        10.0: 50,
        16.0: 68,
        25.0: 89,
        35.0: 110,
        50.0: 134,
        70.0: 171,
        95.0: 207,
        120.0: 239,
        150.0: 272,
        185.0: 310,
        240.0: 364,
    },
    ("B1 (Empotrado/Tubo pared)", "Cu", "XLPE"): {
        1.5: 19.5,
        2.5: 27,
        4.0: 36,
        6.0: 46,
        10.0: 63,
        16.0: 85,
        25.0: 112,
        35.0: 138,
        50.0: 168,
        70.0: 213,
        95.0: 258,
        120.0: 299,
        150.0: 344,
        185.0: 392,
        240.0: 461,
    },
    ("B1 (Empotrado/Tubo pared)", "Al", "PVC"): {
        1.5: 11,
        2.5: 16,
        4.0: 22,
        6.0: 28,
        10.0: 39,
        16.0: 53,
        25.0: 70,
        35.0: 86,
        50.0: 104,
        70.0: 133,
        95.0: 161,
        120.0: 186,
        150.0: 212,
        185.0: 242,
        240.0: 284,
    },
    ("B1 (Empotrado/Tubo pared)", "Al", "XLPE"): {
        1.5: 15,
        2.5: 21,
        4.0: 28,
        6.0: 36,
        10.0: 49,
        16.0: 66,
        25.0: 87,
        35.0: 107,
        50.0: 131,
        70.0: 166,
        95.0: 201,
        120.0: 233,
        150.0: 268,
        185.0: 306,
        240.0: 359,
    },
    ("C (Superficie/Bandeja)", "Cu", "PVC"): {
        1.5: 17.5,
        2.5: 24,
        4.0: 32,
        6.0: 41,
        10.0: 57,
        16.0: 76,
        25.0: 96,
        35.0: 119,
        50.0: 144,
        70.0: 184,
        95.0: 223,
        120.0: 259,
        150.0: 299,
        185.0: 341,
        240.0: 403,
    },
    ("C (Superficie/Bandeja)", "Cu", "XLPE"): {
        1.5: 22,
        2.5: 30,
        4.0: 40,
        6.0: 51,
        10.0: 70,
        16.0: 94,
        25.0: 119,
        35.0: 148,
        50.0: 180,
        70.0: 232,
        95.0: 282,
        120.0: 328,
        150.0: 379,
        185.0: 434,
        240.0: 514,
    },
    ("C (Superficie/Bandeja)", "Al", "PVC"): {
        1.5: 13.5,
        2.5: 18.5,
        4.0: 25,
        6.0: 32,
        10.0: 44,
        16.0: 59,
        25.0: 73,
        35.0: 90,
        50.0: 110,
        70.0: 140,
        95.0: 170,
        120.0: 197,
        150.0: 227,
        185.0: 259,
        240.0: 305,
    },
    ("C (Superficie/Bandeja)", "Al", "XLPE"): {
        1.5: 17,
        2.5: 23,
        4.0: 31,
        6.0: 39,
        10.0: 54,
        16.0: 73,
        25.0: 90,
        35.0: 112,
        50.0: 136,
        70.0: 174,
        95.0: 211,
        120.0: 245,
        150.0: 283,
        185.0: 323,
        240.0: 382,
    },
    ("D (Enterrado bajo tubo)", "Cu", "PVC"): {
        1.5: 18,
        2.5: 24,
        4.0: 31,
        6.0: 39,
        10.0: 52,
        16.0: 67,
        25.0: 86,
        35.0: 103,
        50.0: 122,
        70.0: 151,
        95.0: 179,
        120.0: 203,
        150.0: 230,
        185.0: 258,
        240.0: 297,
    },
    ("D (Enterrado bajo tubo)", "Cu", "XLPE"): {
        1.5: 22,
        2.5: 29,
        4.0: 37,
        6.0: 46,
        10.0: 61,
        16.0: 79,
        25.0: 101,
        35.0: 122,
        50.0: 144,
        70.0: 178,
        95.0: 211,
        120.0: 240,
        150.0: 271,
        185.0: 304,
        240.0: 351,
    },
    ("D (Enterrado bajo tubo)", "Al", "PVC"): {
        1.5: 14,
        2.5: 18.5,
        4.0: 24,
        6.0: 30,
        10.0: 40,
        16.0: 52,
        25.0: 66,
        35.0: 80,
        50.0: 94,
        70.0: 117,
        95.0: 138,
        120.0: 157,
        150.0: 178,
        185.0: 200,
        240.0: 230,
    },
    ("D (Enterrado bajo tubo)", "Al", "XLPE"): {
        1.5: 17,
        2.5: 22,
        4.0: 29,
        6.0: 36,
        10.0: 47,
        16.0: 61,
        25.0: 78,
        35.0: 94,
        50.0: 112,
        70.0: 138,
        95.0: 164,
        120.0: 186,
        150.0: 210,
        185.0: 236,
        240.0: 272,
    },
}

# --- INTERFAZ DE ENTRADA DE DATOS ---
col_izq, col_der = st.columns(2)

with col_izq:
    st.subheader("1. Datos de la Línea y Canalización")
    sistema = st.selectbox("Sistema de alimentación", ["Monofásico", "Trifásico"])
    tension = 230.0 if sistema == "Monofásico" else 400.0
    k_cdt = 2.0 if sistema == "Monofásico" else 1.0

    c1, c2 = st.columns(2)
    material = c1.selectbox(
        "Material conductor", ["Cu (Cobre)", "Al (Aluminio)"]
    )
    mat_key = "Cu" if "Cu" in material else "Al"

    aislamiento = c2.selectbox(
        "Aislamiento", ["PVC (70°C)", "XLPE / EPR (90°C)"]
    )
    ais_key = "PVC" if "PVC" in aislamiento else "XLPE"

    metodo = st.selectbox(
        "Método de instalación (ITC-BT-19)",
        [
            "B1 (Empotrado/Tubo pared)",
            "C (Superficie/Bandeja)",
            "D (Enterrado bajo tubo)",
        ],
    )

    c3, c4 = st.columns(2)
    potencia = c3.number_input(
        "Potencia prevista (W)", min_value=10.0, value=5750.0, step=100.0
    )
    longitud = c4.number_input(
        "Longitud línea (m)", min_value=0.5, value=25.0, step=1.0
    )

    c5, c6 = st.columns(2)
    seccion = c5.selectbox("Sección fase (mm²)", SECCIONES, index=3)
    cos_phi = c6.slider("Factor de potencia cos(φ)", 0.50, 1.00, 0.90, 0.01)

    c7, c8 = st.columns(2)
    factor_temp = c7.number_input(
        "Factor corrección temp. (Kt)", 0.50, 1.20, 1.00, 0.05
    )
    factor_agrup = c8.number_input(
        "Factor agrupamiento (Kg)", 0.40, 1.00, 1.00, 0.05
    )

with col_der:
    st.subheader("2. Límites REBT y Protección Magnetotérmica")
    tipo_circuito = st.selectbox(
        "Límite caída de tensión (ITC-BT-19 / 25)",
        [
            "Viviendas (3%)",
            "Alumbrado interior (3%)",
            "Otros usos / Fuerza industrial (5%)",
            "Derivación individual - Contadores centralizados (1%)",
            "Derivación individual - Contadores por planta (0.5%)",
        ],
    )
    limites_cdt = {
        "Viviendas (3%)": 3.0,
        "Alumbrado interior (3%)": 3.0,
        "Otros usos / Fuerza industrial (5%)": 5.0,
        "Derivación individual - Contadores centralizados (1%)": 1.0,
        "Derivación individual - Contadores por planta (0.5%)": 0.5,
    }
    limite_max_cdt = limites_cdt[tipo_circuito]

    c9, c10 = st.columns(2)
    curva = c9.selectbox(
        "Curva disparo magnético",
        ["Curva B (3-5 In)", "Curva C (5-10 In)", "Curva D (10-20 In)"],
        index=1,
    )
    pdc_ka = c10.selectbox(
        "Poder de corte magnetotérmico (kA)", [4.5, 6.0, 10.0, 15.0, 25.0], index=1
    )

    st.markdown("**Datos para cálculo de Cortocircuito (ITC-BT-22)**")
    c11, c12 = st.columns(2)
    icc_origen_ka = c11.number_input(
        "Icc máxima en origen (kA)",
        min_value=0.5,
        value=4.5,
        step=0.5,
        help="Intensidad de cortocircuito en el cuadro aguas arriba.",
    )
    seccion_neutro = c12.selectbox(
        "Sección neutro (mm²)",
        SECCIONES,
        index=SECCIONES.index(seccion),
        help="Normalmente igual a la fase hasta 16 mm².",
    )

# --- CÁLCULOS TÉCNICOS ---

# 1. Conductividades (γ a Tª servicio y a 20°C para cortocircuito mínimo)
gamma_servicio = {
    ("Cu", "PVC"): 48.0,
    ("Cu", "XLPE"): 44.0,
    ("Al", "PVC"): 30.0,
    ("Al", "XLPE"): 28.0,
}[(mat_key, ais_key)]
gamma_20 = 56.0 if mat_key == "Cu" else 35.0
# Factor 0.8 de tensión en extremo y resistencia a temperatura de cortocircuito (1.25 * R20 aprox)
gamma_cc_min = 44.0 if mat_key == "Cu" else 28.0

# 2. Intensidad de empleo (Ib) y caída de tensión
if sistema == "Monofásico":
    ib = potencia / (tension * cos_phi)
else:
    ib = potencia / (math.sqrt(3) * tension * cos_phi)

caida_v = (k_cdt * potencia * longitud) / (gamma_servicio * seccion * tension)
caida_pct = (caida_v / tension) * 100.0

# 3. Intensidad máxima admisible del cable (Iz)
iz_base = TABLA_IZ[(metodo, mat_key, ais_key)][seccion]
# En trifásico con 3 conductores cargados respecto a tabla base de 2 conductores se aplica ~0.9 si procede, aquí usamos factor directo corregido:
factor_fases = 0.90 if sistema == "Trifásico" else 1.0
iz = iz_base * factor_fases * factor_temp * factor_agrup

# 4. Selección automática del magnetotérmico (In)
# Condición 1: Ib <= In <= Iz
calibres_validos = [c for c in CALIBRES_IN if c >= ib and c <= iz]
in_seleccionado = calibres_validos[0] if calibres_validos else None

# Intensidades convencionales de disparo UNE-EN 60898 (I1 e I2)
if in_seleccionado:
    i1_no_disparo = 1.13 * in_seleccionado
    i2_disparo = 1.45 * in_seleccionado
    limite_sobrecarga_cable = 1.45 * iz
    cumple_sobrecarga = (
        (ib <= in_seleccionado <= iz)
        and (i2_disparo <= limite_sobrecarga_cable)
    )

    # Disparo magnético garantizado (límite superior de la curva)
    factor_mag_max = {"Curva B (3-5 In)": 5.0, "Curva C (5-10 In)": 10.0, "Curva D (10-20 In)": 20.0}[curva]
