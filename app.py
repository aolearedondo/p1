Aquí tienes el código adaptado exactamente a lo que pides: solo solicita los 7 datos de entrada indicados y calcula automáticamente la sección mínima normalizada que cumple todos los criterios del REBT, la caída de tensión, las intensidades de cortocircuito (mínima y máxima) y el magnetotérmico de protección.
(Nota técnica: Para poder calcular las intensidades de cortocircuito sin pedir datos extra, el programa toma como referencia estándar de origen en Baja Tensión un transformador típico de distribución / acometida con una \(I_{cc,\text{máx}}\) en origen de \(6\text{ kA}\) y un límite de caída de tensión del \(3\%\) para viviendas/alumbrado o \(5\%\) para fuerza, que puedes ajustar directamente en dos líneas si lo deseas).

Código app.py simplificado y automático

python
import math
import streamlit as st

st.set_page_config(
    page_title="Cálculo Automático de Línea - REBT",
    page_icon="⚡",
    layout="centered",
)

st.title("⚡ Cálculo Automático de Línea Eléctrica (REBT)")
st.markdown(
    "Introduce los **7 datos de la línea** y el programa calculará"
    " automáticamente la sección óptima, caída de tensión, cortocircuitos y"
    " protección magnetotérmica."
)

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

# --- FORMULARIO: SOLO LOS 7 DATOS DE ENTRADA ---
st.subheader("1. Datos de entrada")

col1, col2 = st.columns(2)
with col1:
    sistema = st.selectbox(
        "1. Sistema de alimentación", ["Monofásico (230 V)", "Trifásico (400 V)"]
    )
    material = st.selectbox(
        "2. Material del conductor", ["Cobre (Cu)", "Aluminio (Al)"]
    )
    aislamiento = st.selectbox(
        "3. Aislamiento", ["PVC (70 °C)", "XLPE / EPR (90 °C)"]
    )
    metodo = st.selectbox(
        "4. Método de instalación",
        [
            "B1 (Empotrado / Tubo en pared)",
            "C (Superficie / Bandeja)",
            "D (Enterrado bajo tubo)",
        ],
    )

with col2:
    potencia = st.number_input(
        "5. Potencia prevista (W)", min_value=10.0, value=5750.0, step=100.0
    )
    longitud = st.number_input(
        "6. Longitud de la línea (m)", min_value=0.5, value=25.0, step=1.0
    )
    cos_phi = st.slider(
        "7. Factor de potencia cos(φ)",
        min_value=0.50,
        max_value=1.00,
        value=0.90,
        step=0.01,
    )

# --- PARÁMETROS NORMATIVOS ESTÁNDAR REBT ---
es_mono = "Monofásico" in sistema
tension = 230.0 if es_mono else 400.0
k_cdt = 2.0 if es_mono else 1.0
mat_key = "Cu" if "Cobre" in material else "Al"
ais_key = "PVC" if "PVC" in aislamiento else "XLPE"

# Límite REBT estándar: 3% en monofásico (viviendas/alumbrado) y 5% en trifásico (fuerza/otros usos)
limite_cdt_pct = 3.0 if es_mono else 5.0
# Icc máxima estándar en cuadro de origen en BT: 6 kA (6000 A)
ICC_ORIGEN_A = 6000.0

gamma_servicio = {
    ("Cu", "PVC"): 48.0,
    ("Cu", "XLPE"): 44.0,
    ("Al", "PVC"): 30.0,
    ("Al", "XLPE"): 28.0,
}[(mat_key, ais_key)]
gamma_cc_min = 44.0 if mat_key == "Cu" else 28.0
k_termica = {
    ("Cu", "PVC"): 115,
    ("Cu", "XLPE"): 143,
    ("Al", "PVC"): 76,
    ("Al", "XLPE"): 94,
}[(mat_key, ais_key)]

# Intensidad que circula (Ib)
if es_mono:
    ib = potencia / (tension * cos_phi)
else:
    ib = potencia / (math.sqrt(3) * tension * cos_phi)

# --- BÚSQUEDA AUTOMÁTICA DE LA SECCIÓN ÓPTIMA ---
# Busca la menor sección normalizada que cumpla simultáneamente:
# 1) Intensidad admisible (Iz >= Ib) y calibre magnetotérmico válido (Ib <= In <= Iz)
# 2) Caída de tensión <= límite REBT (3% mono / 5% tri)
# 3) Protección contra cortocircuito mínimo al final de la línea
solucion = None

for s in SECCIONES:
    # En Aluminio, el REBT (ITC-BT-19) exige sección mínima de 16 mm² en instalaciones interiores/distribución
    if mat_key == "Al" and s < 16.0:
        continue

    iz_base = TABLA_IZ[(metodo, mat_key, ais_key)][s]
    iz = iz_base * (0.90 if not es_mono else 1.0)

    # Magnetotérmico válido
    calibres_ok = [c for c in CALIBRES_IN if ib <= c <= iz]
    if not calibres_ok:
        continue
    in_mag = calibres_ok[0]

    # Comprobación sobrecarga I2 <= 1.45 * Iz
    if (1.45 * in_mag) > (1.45 * iz):
        continue

    # Caída de tensión
    cdt_v = (k_cdt * potencia * longitud) / (gamma_servicio * s * tension)
    cdt_pct = (cdt_v / tension) * 100.0
    if cdt_pct > limite_cdt_pct:
        continue

    # Cálculo de cortocircuitos al final de la línea (sección neutro = fase)
    r_cond = longitud / (gamma_cc_min * s)
    x_cond = 0.00008 * longitud

    # Icc mínima (defecto fase-neutro 230V, factor c=0.8)
    z_bucle = math.sqrt((2 * r_cond) ** 2 + (2 * x_cond) ** 2)
    z_red_min = (0.8 * 230.0) / ICC_ORIGEN_A
    icc_min = (0.8 * 230.0) / (z_red_min + z_bucle)

    # Icc máxima al final de la línea (trifásica simétrica o monofásica en bornes)
    u_fase = tension / (math.sqrt(3) if not es_mono else 1.0)
    z_linea = math.sqrt(r_cond**2 + x_cond**2)
    z_red_max = u_fase / ICC_ORIGEN_A
    icc_max_final = u_fase / (z_red_max + z_linea)

    # Comprobación disparo magnético (Curva C: 10 * In) o térmico < 5s
    i_mag_c = 10.0 * in_mag
    icc_termica_5s = (k_termica * s) / math.sqrt(5.0)
    if icc_min < min(i_mag_c, icc_termica_5s):
        continue

    solucion = {
        "seccion": s,
        "iz": iz,
        "in_mag": in_mag,
        "cdt_v": cdt_v,
        "cdt_pct": cdt_pct,
        "icc_min": icc_min,
        "icc_max_origen": ICC_ORIGEN_A,
        "icc_max_final": icc_max_final,
    }
    break

# --- RESULTADOS ---
st.divider()
st.subheader("2. Resultados del cálculo (REBT)")

if solucion:
    r1, r2 = st.columns(2)
    r1.metric(
        "Sección del cable recomendada",
        f"{solucion['seccion']} mm²",
        delta=f"Iz = {solucion['iz']:.1f} A (Ib = {ib:.2f} A)",
    )
    r2.metric(
        "Caída de tensión en la línea",
        f"{solucion['cdt_v']:.2f} V ({solucion['cdt_pct']:.2f} %)",
        delta=f"Límite REBT: {limite_cdt_pct:.0f}%",
        delta_color="off",
    )

    r3, r4 = st.columns(2)
    r3.metric(
        "Intensidad cortocircuito MÍNIMA (final línea)",
        f"{solucion['icc_min']:.0f} A",
        delta="Defecto Fase-Neutro",
        delta_color="off",
    )
    r4.metric(
        "Intensidad cortocircuito MÁXIMA",
        f"{solucion['icc_max_final']/1000:.2f} kA (final) / 6.00 kA (origen)",
Usa el código con precaución.
delta="Poder corte mín. 6 kA",
delta_color="off",
)
# Detalle de protección magnetotérmica asociada
in_m = solucion["in_mag"]
st.info(
f"🛡️ Protección magnetotérmica asociada (ITC-BT-22): Calibre In ="
f" {in_m} A (Curva C, PdC ≥ 6 kA) | I₁ (no disparo):"
f" {1.13in_m:.2f} A | I₂ (disparo asegurado): {1.45in_m:.2f} A."
)
else:
st.error(
"❌ Ninguna sección normalizada hasta 240 mm² cumple todos los"
" criterios para esa potencia y longitud. Reduce la longitud de la"
" línea o divide la carga en varios circuitos."
)

### Qué hace internamente esta versión:
*   **Recorre automáticamente** todas las secciones normalizadas desde \(1.5\text{ mm}^2\) hasta \(240\text{ mm}^2\) (respetando el mínimo de \(16\text{ mm}^2\) si seleccionas Aluminio según la ITC-BT-19) y elige **la primera sección que cumple simultáneamente** intensidad admisible, caída de tensión y disparo en cortocircuito.
*   Muestra de forma directa los **4 resultados principales** solicitados (sección, caída de tensión en V y %, \(I_{cc,\text{mín}}\) e \(I_{cc,\text{máx}}\)), además del magnetotérmico requerido con sus valores \(I_1\) e \(I_2\).

<FollowUp>
Si quieres ajustar algún criterio interno, dime si prefieres:

* Que el **límite de caída de tensión** (1%, 3% o 5%) sea seleccionable o fijo
* Mostrar también una **tabla comparativa** con cómo se comportan el resto de secciones

Con eso lo dejamos listo a tu gusto.
</FollowUp>
