import math
import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Calculadora Caída de Tensión - REBT",
    page_icon="⚡",
    layout="centered",
)

st.title("⚡ Cálculo de Caída de Tensión (REBT)")
st.markdown(
    "Herramienta basada en el **Reglamento Electrotécnico para Baja"
    " Tensión** (ITC-BT-19 / ITC-BT-25)."
)

# 1. Parámetros del sistema
st.subheader("1. Características de la línea")
col1, col2 = st.columns(2)

with col1:
    sistema = st.selectbox("Tipo de sistema", ["Monofásico", "Trifásico"])
    if sistema == "Monofásico":
        tension = 230.0
        k = 2.0
    else:
        tension = 400.0
        k = 1.0

with col2:
    material_opcion = st.selectbox(
        "Material y aislamiento (Conductividad γ)",
        [
            "Cobre (Cu) - PVC 70°C (γ = 48)",
            "Cobre (Cu) - XLPE/EPR 90°C (γ = 44)",
            "Aluminio (Al) - PVC 70°C (γ = 30)",
            "Aluminio (Al) - XLPE/EPR 90°C (γ = 28)",
        ],
    )
    conductividades = {
        "Cobre (Cu) - PVC 70°C (γ = 48)": 48.0,
        "Cobre (Cu) - XLPE/EPR 90°C (γ = 44)": 44.0,
        "Aluminio (Al) - PVC 70°C (γ = 30)": 30.0,
        "Aluminio (Al) - XLPE/EPR 90°C (γ = 28)": 28.0,
    }
    gamma = conductividades[material_opcion]

# 2. Datos técnicos
st.subheader("2. Datos eléctricos y dimensionales")
col3, col4 = st.columns(2)

with col3:
    potencia = st.number_input(
        "Potencia prevista (W)", min_value=1.0, value=5750.0, step=100.0
    )
    longitud = st.number_input(
        "Longitud de la línea (m)", min_value=0.1, value=25.0, step=1.0
    )

with col4:
    secciones_normalizadas = [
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
    seccion = st.selectbox(
        "Sección del conductor (mm²)", secciones_normalizadas, index=3
    )
    cos_phi = st.slider(
        "Factor de potencia cos(φ)",
        min_value=0.50,
        max_value=1.00,
        value=0.90,
        step=0.01,
    )

# 3. Límite reglamentario
st.subheader("3. Tipo de instalación")
tipo_circuito = st.selectbox(
    "Límite máximo permitido según REBT",
    [
        "Viviendas (3%)",
        "Alumbrado interior (3%)",
        "Otros usos / Fuerza industrial (5%)",
        "Derivación individual - Contadores centralizados (1%)",
        "Derivación individual - Contadores por planta (0.5%)",
    ],
)

limites = {
    "Viviendas (3%)": 3.0,
    "Alumbrado interior (3%)": 3.0,
    "Otros usos / Fuerza industrial (5%)": 5.0,
    "Derivación individual - Contadores centralizados (1%)": 1.0,
    "Derivación individual - Contadores por planta (0.5%)": 0.5,
}
limite_max = limites[tipo_circuito]

# Cálculos
caida_v = (k * potencia * longitud) / (gamma * seccion * tension)
caida_porcentaje = (caida_v / tension) * 100

if sistema == "Monofásico":
    intensidad = potencia / (tension * cos_phi)
else:
    intensidad = potencia / (math.sqrt(3) * tension * cos_phi)

# Resultados
st.divider()
st.subheader("📊 Resultados del cálculo")

m1, m2, m3 = st.columns(3)
m1.metric("Intensidad (I)", f"{intensidad:.2f} A")
m2.metric("Caída de tensión (V)", f"{caida_v:.2f} V")
m3.metric(
    "Caída de tensión (%)",
    f"{caida_porcentaje:.2f} %",
    delta=f"Límite: {limite_max}%",
    delta_color="off",
)

if caida_porcentaje <= limite_max:
    st.success(
        f"✅ **CUMPLE con el REBT.** La caída ({caida_porcentaje:.2f}%) es"
        f" inferior o igual al límite del {limite_max}%."
    )
else:
    seccion_min = (k * potencia * longitud) / (
        gamma * (tension * (limite_max / 100)) * tension
    )
    # Buscar la sección normalizada inmediatamente superior
    seccion_recomendada = next(
        (s for s in secciones_normalizadas if s >= seccion_min),
        "Superior a 240 mm²",
    )

    st.error(
        f"❌ **NO CUMPLE con el REBT.** Supera el límite máximo del"
        f" {limite_max}%."
    )
    st.info(
        f"💡 **Solución recomendada:** Sección mínima teórica:"
        f" **{seccion_min:.2f} mm²** → Elige sección normalizada de"
        f" **{seccion_recomendada} mm²**."
    )
