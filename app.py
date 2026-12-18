import math
import streamlit as st

st.set_page_config(
    page_title="Cálculo Automático de Línea - REBT",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ Cálculo Automático de Línea Eléctrica (REBT)")
st.markdown(
    "Dimensionamiento según **ITC-BT-19**, **ITC-BT-22** y **Guía-BT-Anexo 3**"
    " (sección mínima, intensidades, temperatura, caída de tensión y"
    " cortocircuitos)."
)
st.divider()

# --- TABLAS DE REFERENCIA REBT / UNE-HD 60364-5-52 ---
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

PODERES_CORTE_KA = [6, 10, 15, 25, 36, 50]

LIMITES_CDT_ITC_BT_19 = {
    "Viviendas (cualquier circuito interior)": {
        "limite": 3.0,
        "fuente": "ITC-BT-19, apdo. 2.2.2 (Instalaciones interiores de viviendas)",
    },
    "Otras instalaciones interiores / receptoras: Alumbrado": {
        "limite": 3.0,
        "fuente": "ITC-BT-19, apdo. 2.2.2 (Alumbrado en otras instalaciones)",
    },
    "Otras instalaciones interiores / receptoras: Demás usos (fuerza, tomas...)": {
        "limite": 5.0,
        "fuente": "ITC-BT-19, apdo. 2.2.2 (Demás usos en otras instalaciones)",
    },
    "Instalación industrial con transformador propio en AT: Alumbrado": {
        "limite": 4.5,
        "fuente": "ITC-BT-19, apdo. 2.2.2 (Alumbrado desde transformador propio AT)",
    },
    "Instalación industrial con transformador propio en AT: Demás usos": {
        "limite": 6.5,
        "fuente": "ITC-BT-19, apdo. 2.2.2 (Demás usos desde transformador propio AT)",
    },
}

TABLA_IZ = {
    ("B1 (Empotrado / Tubo en pared)", "Cu", "PVC"): {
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
    ("B1 (Empotrado / Tubo en pared)", "Cu", "XLPE"): {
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
    ("B1 (Empotrado / Tubo en pared)", "Al", "PVC"): {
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
    ("B1 (Empotrado / Tubo en pared)", "Al", "XLPE"): {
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
    ("C (Superficie / Bandeja)", "Cu", "PVC"): {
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
    ("C (Superficie / Bandeja)", "Cu", "XLPE"): {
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
    ("C (Superficie / Bandeja)", "Al", "PVC"): {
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
    ("C (Superficie / Bandeja)", "Al", "XLPE"): {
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

# --- ESTRUCTURA EN 2 COLUMNAS PRINCIPALES ---
col_entrada, col_resultados = st.columns([1, 1.3], gap="large")

# ==================== COLUMNA 1: DATOS DE ENTRADA ====================
with col_entrada:
    st.subheader("1. Datos de entrada")

    tipo_instalacion = st.selectbox(
        "Tipo de instalación y uso (ITC-BT-19, apdo. 2.2.2)",
        list(LIMITES_CDT_ITC_BT_19.keys()),
    )
    sistema = st.selectbox(
        "Sistema de alimentación", ["Monofásico (230 V)", "Trifásico (400 V)"]
    )
    material = st.selectbox(
        "Material del conductor", ["Cobre (Cu)", "Aluminio (Al)"]
    )
    aislamiento = st.selectbox(
        "Aislamiento", ["PVC (70 °C)", "XLPE / EPR (90 °C)"]
    )
    metodo = st.selectbox(
        "Método de instalación",
        [
            "B1 (Empotrado / Tubo en pared)",
            "C (Superficie / Bandeja)",
            "D (Enterrado bajo tubo)",
        ],
    )
    potencia = st.number_input(
        "Potencia prevista (W)", min_value=10.0, value=5750.0, step=100.0
    )
    longitud = st.number_input(
        "Longitud de la línea (m)", min_value=0.5, value=25.0, step=1.0
    )
    cos_phi = st.slider(
        "Factor de potencia cos(φ)",
        min_value=0.50,
        max_value=1.00,
        value=0.90,
        step=0.01,
    )
    r_previa = st.number_input(
        "Resistencia aguas arriba desde CGP (Ω) [Anexo 3]",
        min_value=0.0,
        value=0.0635,
        step=0.005,
        format="%.4f",
        help=(
            "Suma de resistencias (ida + vuelta) de LGA y DI hasta el origen"
            " de esta línea. Si se desconoce, dejar un valor conservador (ej."
            " 0.0635 Ω) o 0 Ω si parte de CGP."
        ),
    )

# --- CÁLCULOS TÉCNICOS ---
es_mono = "Monofásico" in sistema
tension = 230.0 if es_mono else 400.0
tension_fn = 230.0  # Tensión fase-neutro nominal (Guía-BT-Anexo 3)
k_cdt = 2.0 if es_mono else 1.0
mat_key = "Cu" if "Cobre" in material else "Al"
ais_key = "PVC" if "PVC" in aislamiento else "XLPE"

# Límite reglamentario de caída de tensión según ITC-BT-19, apdo. 2.2.2
info_cdt = LIMITES_CDT_ITC_BT_19[tipo_instalacion]
limite_cdt_pct = info_cdt["limite"]
fuente_cdt = info_cdt["fuente"]

# Temperaturas de referencia según REBT / UNE-HD 60364-5-52
temp_amb = 20.0 if metodo.startswith("D") else 30.0
temp_max_ais = 70.0 if ais_key == "PVC" else 90.0

# Conductividad en servicio (70 °C PVC / 90 °C XLPE)
gamma_servicio = {
    ("Cu", "PVC"): 48.0,
    ("Cu", "XLPE"): 44.0,
    ("Al", "PVC"): 30.0,
    ("Al", "XLPE"): 28.0,
}[(mat_key, ais_key)]

# Resistividad a 20 °C según Guía-BT-Anexo 3 (Ω·mm²/m)
rho_20 = 0.018 if mat_key == "Cu" else 0.029

# Intensidad de diseño (Ib)
if es_mono:
    ib = potencia / (tension * cos_phi)
else:
    ib = potencia / (math.sqrt(3) * tension * cos_phi)

solucion = None

for s in SECCIONES:
    if mat_key == "Al" and s < 16.0:
        continue

    iz_base = TABLA_IZ[(metodo, mat_key, ais_key)][s]
    iz = iz_base * (0.90 if not es_mono else 1.0)

    # 1ª condición de sobrecarga: Ib <= In <= Iz
    calibres_ok = [c for c in CALIBRES_IN if ib <= c <= iz]
    if not calibres_ok:
        continue
    in_mag = calibres_ok[0]

    # 2ª condición de sobrecarga: I2 <= 1.45 * Iz (con I2 = 1.45 * In)
    if (1.45 * in_mag) > (1.45 * iz):
        continue

    # Comprobación de caída de tensión según ITC-BT-19, apdo. 2.2.2
    cdt_v = (k_cdt * potencia * longitud) / (gamma_servicio * s * tension)
    cdt_pct = (cdt_v / tension) * 100.0
    if cdt_pct > limite_cdt_pct:
        continue

    # =========================================================================
    # CÁLCULO DE CORTOCIRCUITO SEGÚN GUÍA-BT-ANEXO 3
    # Fórmula simplificada: Icc = (0,8 * U) / R  (con U = 230 V y X_L ≈ 0)
    # =========================================================================

    # 1. Icc MÁXIMA en el origen de la línea (L = 0 m, a 20 °C, usando r_previa)
    if r_previa > 0:
        icc_max_origen = (0.8 * tension_fn) / r_previa
    else:
        icc_max_origen = 6000.0

    # 2. Icc MÁXIMA al final de la línea (conductores a 20 °C, bucle 2 * L)
    r_bucle_20 = rho_20 * (2.0 * longitud) / s
    r_total_20 = r_previa + r_bucle_20
    icc_max_final = (0.8 * tension_fn) / r_total_20

    # 3. Icc MÍNIMA al final de la línea (conductores calientes a temp. máx. servicio)
    r_bucle_caliente = (2.0 * longitud) / (gamma_servicio * s)
    r_total_caliente = r_previa + r_bucle_caliente
    icc_min = (0.8 * tension_fn) / r_total_caliente

    # Comprobación estricta de disparo magnético instantáneo: Im < Icc_mín (Curva C: Im = 10 * In)
    i_mag_c = 10.0 * in_mag
    if icc_min <= i_mag_c:
        continue

    # Selección estricta de poder de corte normalizado: PdC > Icc_máx
    icc_max_ka = icc_max_origen / 1000.0
    pdc_ok = [p for p in PODERES_CORTE_KA if p > icc_max_ka]
    if not pdc_ok:
        continue
    pdc_min = pdc_ok[0]

    # Temperatura estimada que alcanza el conductor en régimen permanente
    temp_cable = temp_amb + (temp_max_ais - temp_amb) * ((ib / iz) ** 2)

    solucion = {
        "seccion": s,
        "iz": iz,
        "temp_cable": temp_cable,
        "in_mag": in_mag,
        "pdc_min": pdc_min,
        "cdt_v": cdt_v,
        "cdt_pct": cdt_pct,
        "icc_min": icc_min,
        "icc_max_final": icc_max_final,
        "icc_max_origen": icc_max_origen,
    }
    break

# ==================== COLUMNA 2: RESULTADOS ====================
with col_resultados:
    st.subheader("2. Resultados del cálculo (REBT)")

    if solucion:
        # Fila 1: Sección, Intensidad de diseño e Intensidad admisible
        r1, r2, r3 = st.columns(3)
        r1.metric(
            "Sección del cable",
            f"{solucion['seccion']} mm²",
            delta=f"{mat_key} / {ais_key}",
            delta_color="off",
        )
        r2.metric(
            "Intensidad de diseño (Ib)",
            f"{ib:.2f} A",
            delta="Corriente de empleo",
            delta_color="off",
        )
        r3.metric(
            "Intensidad admisible (Iz)",
            f"{solucion['iz']:.1f} A",
            delta=f"Margen: +{solucion['iz'] - ib:.1f} A",
        )

        st.write("")

        # Fila 2: Temperatura del cable y Caída de tensión
        r4, r5 = st.columns(2)
        r4.metric(
            "Temperatura del cable",
            f"{solucion['temp_cable']:.1f} °C",
            delta=f"Máx. admisible: {temp_max_ais:.0f} °C (Amb. {temp_amb:.0f} °C)",
            delta_color="off",
        )
        r5.metric(
            "Caída de tensión",
            f"{solucion['cdt_v']:.2f} V ({solucion['cdt_pct']:.2f} %)",
            delta=f"Límite máx.: {limite_cdt_pct:.1f} % ({fuente_cdt})",
            delta_color="off",
        )

        st.write("")

        # Fila 3: Intensidades de cortocircuito mínima y máxima (Anexo 3)
        r6, r7 = st.columns(2)
        r6.metric(
            "Icc MÍNIMA (final línea, caliente)",
            f"{solucion['icc_min']:.0f} A",
            delta="Defecto Fase-Neutro / Tierra (Anexo 3)",
            delta_color="off",
        )
        pdc_m = solucion["pdc_min"]
        r7.metric(
            "Icc MÁXIMA (a 20 °C)",
            f"{solucion['icc_max_final']/1000:.2f} kA (final) / {solucion['icc_max_origen']/1000:.2f} kA (origen)",
            delta=f"Poder de corte asignado: {pdc_m} kA",
            delta_color="off",
        )

        st.divider()

        # Cálculo de parámetros de disparo y verificación ITC-BT-22
        in_m = solucion["in_mag"]
        iz_m = solucion["iz"]
        i1 = 1.13 * in_m
        i2 = 1.45 * in_m
        i2_lim = 1.45 * iz_m
        im_c = 10.0 * in_m
        icc_max_ka = solucion["icc_max_origen"] / 1000.0
        icc_min_a = solucion["icc_min"]

        st.info(
            "🛡️ **Protección magnetotérmica y verificaciones (ITC-BT-22):**\n\n"
            f"* **Calibre nominal ($I_n$):** {in_m} A (Curva C, PdC = {pdc_m} kA)\n"
            f"* **Corrientes convencionales:** No disparo $I_1 = {i1:.2f}\\text{{ A}}$ | Disparo $I_2 = {i2:.2f}\\text{{ A}}$ | Magnético $I_m = {im_c:.0f}\\text{{ A}}$\n\n"
            "**Comprobaciones reglamentarias:**\n"
            f"* ✅ **Caída de tensión ({fuente_cdt}):** $\\Delta U \\le {limite_cdt_pct:.1f}\\% \\rightarrow$ **{solucion['cdt_pct']:.2f} % ≤ {limite_cdt_pct:.1f} %**\n"
            f"* ✅ **Sobrecargas (1ª condición):** $I_b \\le I_n \\le I_z \\rightarrow$ **{ib:.2f} A ≤ {in_m} A ≤ {iz_m:.1f} A**\n"
            f"* ✅ **Sobrecargas (2ª condición):** $I_2 \\le 1.45 \\cdot I_z \\rightarrow$ **{i2:.2f} A ≤ {i2_lim:.2f} A**\n"
            f"* ✅ **Poder de corte (Icc máx.):** $PdC > I_{{cc,\\text{{máx}}}} \\rightarrow$ **{pdc_m} kA > {icc_max_ka:.2f} kA**\n"
            f"* ✅ **Disparo magnético (Icc mín.):** $I_m < I_{{cc,\\text{{mín}}}} \\rightarrow$ **{im_c:.0f} A < {icc_min_a:.0f} A**"
        )
    else:
        st.error(
            "❌ **Ninguna sección normalizada hasta 240 mm² cumple todos los"
            " criterios** para esa potencia y longitud. Reduce la longitud de"
            " la línea o divide la carga en varios circuitos."
        )
