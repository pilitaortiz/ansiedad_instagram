import streamlit as st
import pickle
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ── CONFIG
st.set_page_config(
    page_title="Instagram y ansiedad — POC",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ── CARGAR MODELO
@st.cache_resource
def load_model():
    with open('modelo_ansiedad_instagram.pkl', 'rb') as f:
        return pickle.load(f)

artifacts = load_model()
model     = artifacts['model']
scaler    = artifacts['scaler']
le        = artifacts['label_encoder']
features  = artifacts['features']

# ── CONSTANTES
SURVEY_DIST   = {'Bajo': 28.7, 'Medio': 43.6, 'Alto': 27.7}   # encuesta propia n=94
KAGGLE_MED    = {'distraccion_redes': 3.0, 'inquietud_sin_redes': 3.0}
COLORS        = {'Bajo': '#1D9E75', 'Medio': '#EF9F27', 'Alto': '#E24B4A'}
ICONS         = {'Bajo': '🟢', 'Medio': '🟡', 'Alto': '🔴'}

TIEMPO_MAP = {
    'Menos de 1 hora':   0.5,
    'Entre 1 y 2 horas': 1.5,
    'Entre 2 y 4 horas': 3.0,
    'Más de 4 horas':    5.0
}

LABELS_GAD7 = [
    "Sentirte nervioso/a, ansioso/a o muy alterado/a",
    "No poder dejar de preocuparte o controlar tu preocupación",
    "Preocuparte demasiado por distintas cosas",
    "Tener dificultad para relajarte",
    "Estar tan inquieto/a que es difícil quedarte quieto/a",
    "Enojarte o irritarte fácilmente",
    "Sentir miedo como si algo terrible pudiera pasar"
]

GAD7_OPTS = {
    "0 — Nunca": 0,
    "1 — Varios días": 1,
    "2 — Más de la mitad de los días": 2,
    "3 — Casi todos los días": 3
}

SLIDER_LABELS = {1:"1 — Nunca", 2:"2", 3:"3 — A veces", 4:"4", 5:"5 — Siempre"}

# ── SESSION STATE
for key, default in [('step', 0), ('answers', {})]:
    if key not in st.session_state:
        st.session_state[key] = default

def go(n):
    st.session_state.step = n
    st.rerun()

# ── FUNCIONES
def predict_risk(ans):
    X = pd.DataFrame([{
        'tiempo_horas':       TIEMPO_MAP.get(ans.get('tiempo_uso', 'Entre 1 y 2 horas'), 1.5),
        'comparacion_social': ans.get('comparacion_social', 3),
        'busqueda_validacion': ans.get('busqueda_validacion', 3),
        'uso_sin_proposito':  ans.get('uso_sin_proposito', 3),
        'distraccion_redes':  KAGGLE_MED['distraccion_redes'],
        'inquietud_sin_redes': KAGGLE_MED['inquietud_sin_redes'],
    }])
    X_sc  = scaler.transform(X)
    pred  = le.inverse_transform(model.predict(X_sc))[0]
    proba = dict(zip(le.classes_, model.predict_proba(X_sc)[0]))
    return pred, proba

def compute_gad7(ans):
    return sum(ans.get(f'gad7_{i}', 0) for i in range(7))

def gad7_category(score):
    if score <= 4:  return "Mínima (0-4)",  "Bajo"
    if score <= 9:  return "Leve (5-9)",    "Medio"
    if score <= 14: return "Moderada (10-14)", "Alto"
    return "Severa (15-21)", "Alto"

def save_to_sheets(row_data):
    try:
        import gspread
        from google.oauth2.service_account import Credentials
        creds = Credentials.from_service_account_info(
            dict(st.secrets["gcp_service_account"]),
            scopes=['https://spreadsheets.google.com/feeds',
                    'https://www.googleapis.com/auth/drive'])
        sh = gspread.authorize(creds).open_by_url(st.secrets["sheet_url"])
        sh.sheet1.append_row(list(row_data.values()))
        return True
    except Exception:
        return False

# ──────────────────────────────────────────────────────
# HEADER (siempre visible)
# ──────────────────────────────────────────────────────
st.title("Instagram y ansiedad")
st.caption("Prueba de concepto · Universidad de Palermo · 2026")

step = st.session_state.step
if 1 <= step <= 3:
    st.progress(step / 3, text=f"Paso {step} de 3")
st.divider()

# ──────────────────────────────────────────────────────
# PASO 0: BIENVENIDA
# ──────────────────────────────────────────────────────
if step == 0:
    st.subheader("Clasificador de perfil de riesgo")
    st.markdown("""
Este clasificador forma parte de una investigación sobre el uso de Instagram y su
relación con la ansiedad (Universidad de Palermo, 2026).

Responderás **3 bloques de preguntas** en menos de 3 minutos:

1. Datos personales básicos  
2. Hábitos de uso de Instagram  
3. Escala GAD-7 de bienestar mental  

Al finalizar vas a ver tu clasificación de perfil de riesgo y cómo se compara con
la muestra del estudio (n=94).
""")
    st.info("Anónimo · Sin datos identificatorios · No constituye diagnóstico clínico",
            icon="ℹ️")
    st.write("")
    if st.button("Comenzar →", type="primary", use_container_width=True):
        go(1)

# ──────────────────────────────────────────────────────
# PASO 1: DATOS PERSONALES
# ──────────────────────────────────────────────────────
elif step == 1:
    st.subheader("Paso 1 — Datos personales")

    edad      = st.number_input("¿Cuántos años tenés?", min_value=16, max_value=80, value=25)
    genero    = st.selectbox("¿Con qué género te identificás?",
                             ["Femenino", "Masculino", "No binario / Otro", "Prefiero no decir"])
    situacion = st.selectbox("¿Cuál es tu situación actual?",
                             ["Estudiante", "Trabajador/a", "Estudiante y trabajador/a", "Otro"])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Volver", use_container_width=True):
            go(0)
    with col2:
        if st.button("Siguiente →", type="primary", use_container_width=True):
            st.session_state.answers.update(
                {'edad': edad, 'genero': genero, 'situacion': situacion})
            go(2)

# ──────────────────────────────────────────────────────
# PASO 2: HÁBITOS EN INSTAGRAM
# ──────────────────────────────────────────────────────
elif step == 2:
    st.subheader("Paso 2 — Hábitos en Instagram")

    tiempo_uso = st.radio(
        "¿Cuánto tiempo usás Instagram por día?",
        list(TIEMPO_MAP.keys()),
        help="Podés verificarlo en Configuración → Tu actividad → Tiempo en la app"
    )

    st.write("")
    comparacion = st.select_slider(
        "¿Con qué frecuencia te comparás con personas que seguís?",
        options=[1, 2, 3, 4, 5],
        value=3,
        format_func=lambda x: SLIDER_LABELS[x]
    )

    validacion = st.select_slider(
        "¿Con qué frecuencia te preocupa la cantidad de likes o interacciones que recibís?",
        options=[1, 2, 3, 4, 5],
        value=3,
        format_func=lambda x: SLIDER_LABELS[x]
    )

    sin_proposito = st.select_slider(
        "¿Con qué frecuencia abrís Instagram sin un objetivo específico?",
        options=[1, 2, 3, 4, 5],
        value=3,
        format_func=lambda x: SLIDER_LABELS[x]
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Volver", use_container_width=True):
            go(1)
    with col2:
        if st.button("Siguiente →", type="primary", use_container_width=True):
            st.session_state.answers.update({
                'tiempo_uso':          tiempo_uso,
                'comparacion_social':  comparacion,
                'busqueda_validacion': validacion,
                'uso_sin_proposito':   sin_proposito
            })
            go(3)

# ──────────────────────────────────────────────────────
# PASO 3: GAD-7
# ──────────────────────────────────────────────────────
elif step == 3:
    st.subheader("Paso 3 — Bienestar mental (GAD-7)")
    st.caption("Durante las **últimas 2 semanas**, ¿con qué frecuencia te molestaron los siguientes problemas?")
    st.write("")

    gad7_resp = {}
    for i, label in enumerate(LABELS_GAD7):
        resp = st.selectbox(label, list(GAD7_OPTS.keys()), key=f"gad7_{i}")
        gad7_resp[f'gad7_{i}'] = GAD7_OPTS[resp]

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Volver", use_container_width=True):
            go(2)
    with col2:
        if st.button("Ver mi resultado →", type="primary", use_container_width=True):
            st.session_state.answers.update(gad7_resp)
            go(4)

# ──────────────────────────────────────────────────────
# PASO 4: RESULTADOS
# ──────────────────────────────────────────────────────
elif step == 4:
    ans          = st.session_state.answers
    prediction, probas = predict_risk(ans)
    gad7_score   = compute_gad7(ans)
    gad7_cat, gad7_level = gad7_category(gad7_score)

    # Guardar en Google Sheets
    row = {
        'timestamp':          datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'edad':               ans.get('edad', ''),
        'genero':             ans.get('genero', ''),
        'situacion':          ans.get('situacion', ''),
        'tiempo_uso':         ans.get('tiempo_uso', ''),
        'comparacion_social': ans.get('comparacion_social', ''),
        'busqueda_validacion': ans.get('busqueda_validacion', ''),
        'uso_sin_proposito':  ans.get('uso_sin_proposito', ''),
        'gad7_total':         gad7_score,
        'gad7_categoria':     gad7_cat,
        'prediccion_modelo':  prediction
    }
    saved = save_to_sheets(row)

    # ── NIVEL DE RIESGO
    st.subheader("Tu perfil de riesgo")
    st.markdown(f"## {ICONS[prediction]} Nivel {prediction}")

    descriptions = {
        'Bajo':  "Tu patrón de uso no muestra señales de riesgo significativas. "
                 "El tipo de uso que describís está asociado a menores niveles de ansiedad en la muestra.",
        'Medio': "Tu patrón de uso muestra algunas características asociadas a ansiedad moderada, "
                 "principalmente en la frecuencia de comparación social.",
        'Alto':  "Tu patrón de uso presenta factores que la investigación asocia a niveles elevados "
                 "de ansiedad. **Este resultado no es un diagnóstico clínico.** Si sentís que "
                 "necesitás apoyo, considerá consultar con un profesional de salud mental."
    }
    st.write(descriptions[prediction])

    # ── MÉTRICAS
    st.write("")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Puntaje GAD-7", f"{gad7_score} / 21")
        st.caption(f"Categoría clínica: **{gad7_cat}**")
    with col2:
        st.metric("Clasificación del modelo", f"Nivel {prediction}")
        st.caption(f"GAD-7 indica nivel: **{gad7_level}**")

    if prediction == gad7_level:
        st.success("La predicción del modelo coincide con tu puntaje GAD-7.")
    else:
        st.info(f"El modelo predijo **{prediction}** por tus hábitos; tu GAD-7 indica **{gad7_level}**. "
                f"Esta diferencia es esperada — el modelo no tiene acceso a todos los factores "
                f"que influyen en la ansiedad.")

    st.divider()

    # ── VISUALIZACIONES
    st.subheader("Comparación con la muestra del estudio (n=94)")

    levels = ['Bajo', 'Medio', 'Alto']
    idx    = levels.index(prediction)
    vals   = [SURVEY_DIST[l] for l in levels]
    pvals  = [round(probas.get(l, 0) * 100, 1) for l in levels]
    bar_colors = [COLORS[l] for l in levels]

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        traces1 = [go.Bar(
            x=[levels[i]], y=[vals[i]],
            name=levels[i],
            marker_color=bar_colors[i],
            marker_line_color='black' if i == idx else bar_colors[i],
            marker_line_width=3 if i == idx else 0,
            text=f'{vals[i]}%', textposition='outside',
            showlegend=False
        ) for i in range(3)]
        fig1 = go.Figure(data=traces1)
        fig1.update_layout(
            title='Distribución de la muestra<br><sup>tu perfil = barra remarcada</sup>',
            yaxis_title='Porcentaje (%)', yaxis_range=[0, 60],
            barmode='group', height=350,
            margin=dict(t=60, b=20, l=20, r=20)
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col_g2:
        traces2 = [go.Bar(
            x=[levels[i]], y=[pvals[i]],
            name=levels[i],
            marker_color=bar_colors[i],
            marker_line_color='black' if i == idx else bar_colors[i],
            marker_line_width=3 if i == idx else 0,
            text=f'{pvals[i]}%', textposition='outside',
            showlegend=False
        ) for i in range(3)]
        fig2 = go.Figure(data=traces2)
        fig2.update_layout(
            title='Probabilidad estimada<br><sup>por el modelo</sup>',
            yaxis_title='Probabilidad (%)', yaxis_range=[0, 100],
            barmode='group', height=350,
            margin=dict(t=60, b=20, l=20, r=20)
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # ── HALLAZGOS
    st.subheader("Hallazgos de la investigación")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Comparación social → ansiedad",
                  "r = 0,408", "p < 0,001 ✓", delta_color="off")
    with col2:
        st.metric("Likes / interacciones → ansiedad",
                  "r = 0,216", "p = 0,037 ✓", delta_color="off")
    with col3:
        st.metric("Tiempo de uso → ansiedad (encuesta)",
                  "r = 0,069", "p = 0,508 ✗", delta_color="off")
    st.caption("La comparación social predice la ansiedad con más fuerza que el tiempo de uso por sí solo.")

    st.divider()

    # ── DESCARGA
    df_export = pd.DataFrame([row])
    csv = df_export.to_csv(index=False, encoding='utf-8-sig')
    st.download_button(
        "⬇ Descargar mis respuestas (CSV)",
        csv, "mis_respuestas_poc.csv", "text/csv",
        use_container_width=True
    )

    if st.button("↩ Responder de nuevo", use_container_width=True):
        st.session_state.step = 0
        st.session_state.answers = {}
        st.rerun()

    if saved:
        st.caption("✓ Respuesta registrada en la base de datos del estudio.")
