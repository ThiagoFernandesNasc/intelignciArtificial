import contextlib
import io
import os

import streamlit as st

from t7_wineexpert_completo import (
    agente_wine_react,
    buscar_dicas_sommelier,
    prever_vinho_premium,
)


st.set_page_config(
    page_title="WineExpert-AI",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: #f4f6f7;
        color: #172026;
    }
    .block-container {
        padding-top: 28px;
        padding-bottom: 36px;
        max-width: 1180px;
    }
    h1, h2, h3 {
        color: #172026;
        letter-spacing: 0;
    }
    h2, h3 {
        margin-top: 0;
    }
    label, [data-testid="stWidgetLabel"] p {
        color: #1f2b32 !important;
        font-weight: 700;
    }
    [data-testid="stNumberInput"] input {
        color: #ffffff;
        background: #20242d;
        border-radius: 8px;
        border: 1px solid #3a404b;
        min-height: 42px;
        font-weight: 700;
    }
    [data-testid="stSidebar"] {
        background: #172026;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #f7fafc !important;
    }
    [data-testid="stSidebar"] input {
        background: #ffffff;
        color: #172026;
        border-radius: 8px;
    }
    .hero {
        border-radius: 8px;
        padding: 24px 28px;
        margin-bottom: 22px;
        background:
            linear-gradient(120deg, rgba(122, 29, 43, 0.96), rgba(31, 43, 50, 0.96)),
            radial-gradient(circle at 82% 18%, rgba(214, 169, 92, 0.75), transparent 24%);
        color: #ffffff;
        border: 1px solid rgba(255, 255, 255, 0.14);
    }
    .hero h1 {
        color: #ffffff;
        font-size: 2.45rem;
        line-height: 1.05;
        margin: 0 0 8px 0;
    }
    .hero p {
        max-width: 760px;
        margin: 0;
        color: #f6e7d0;
        font-size: 1.02rem;
    }
    .hero-row {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        margin-top: 18px;
    }
    .pill {
        border: 1px solid rgba(255, 255, 255, 0.24);
        border-radius: 999px;
        padding: 7px 12px;
        font-size: 0.86rem;
        color: #ffffff;
        background: rgba(255, 255, 255, 0.10);
    }
    .section-title {
        color: #172026;
        font-size: 1.35rem;
        font-weight: 800;
        margin: 2px 0 14px 0;
    }
    .panel {
        background: #ffffff;
        border: 1px solid #dbe2e7;
        border-radius: 8px;
        padding: 18px;
        box-shadow: 0 10px 24px rgba(23, 32, 38, 0.06);
    }
    .metric-card {
        border: 1px solid #dbe2e7;
        border-radius: 8px;
        padding: 18px;
        background: #ffffff;
        min-height: 118px;
        box-shadow: 0 10px 24px rgba(23, 32, 38, 0.06);
    }
    .metric-card strong {
        color: #60717c;
        font-size: 0.88rem;
        text-transform: uppercase;
    }
    .metric-card h2 {
        color: #7a1d2b;
        margin: 8px 0 4px 0;
    }
    .metric-card p {
        color: #33424b;
        margin-bottom: 0;
    }
    .insight-box {
        background: #ffffff;
        border: 1px solid #dbe2e7;
        border-radius: 8px;
        padding: 16px 18px;
        margin-top: 14px;
        box-shadow: 0 10px 24px rgba(23, 32, 38, 0.06);
    }
    .result-box {
        border-left: 5px solid #7a1d2b;
        padding: 20px 22px;
        background: #ffffff;
        border-radius: 8px;
        line-height: 1.6;
        box-shadow: 0 10px 24px rgba(23, 32, 38, 0.08);
    }
    .small-note {
        color: #cbd5dc;
        font-size: 0.92rem;
    }
    div.stButton > button {
        background: #7a1d2b;
        color: white;
        border-radius: 8px;
        border: 0;
        min-height: 44px;
        font-weight: 700;
    }
    div.stButton > button:hover {
        background: #5f1520;
        color: white;
        border: 0;
    }
    [data-testid="stExpander"] {
        border: 1px solid #dbe2e7;
        border-radius: 8px;
        background: #ffffff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def montar_pergunta(dados):
    return f"""
    Qual vinho tinto tem qualidade suficiente para a linha premium da loja
    com base nos dados físico-químicos abaixo?

    Gere tambem uma descrição sensorial automatizada para a página de produto
    e uma recomendação de harmonização.

    fixed_acidity: {dados["fixed_acidity"]}
    volatile_acidity: {dados["volatile_acidity"]}
    citric_acid: {dados["citric_acid"]}
    residual_sugar: {dados["residual_sugar"]}
    chlorides: {dados["chlorides"]}
    free_sulfur_dioxide: {dados["free_sulfur_dioxide"]}
    total_sulfur_dioxide: {dados["total_sulfur_dioxide"]}
    density: {dados["density"]}
    ph: {dados["ph"]}
    sulphates: {dados["sulphates"]}
    alcohol: {dados["alcohol"]}
    """


def rodar_agente_com_trace(pergunta):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        resposta = agente_wine_react(pergunta, max_steps=5)
    return resposta, buffer.getvalue()


def obter_chave_configurada():
    try:
        return st.secrets.get("OPENAI_API_KEY", "")
    except Exception:
        return ""


st.markdown(
    """
    <div class="hero">
        <h1>WineExpert-AI</h1>
        <p>Agente ReAct para classificar vinhos tintos, interpretar o score do modelo e gerar texto comercial para a loja.</p>
        <div class="hero-row">
            <span class="pill">Red Wine Quality</span>
            <span class="pill">RandomForest</span>
            <span class="pill">ReAct max_steps=5</span>
            <span class="pill">Descricao + harmonizacao</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Configuracao")
    chave_secrets = obter_chave_configurada()
    if chave_secrets:
        os.environ["OPENAI_API_KEY"] = chave_secrets
        st.success("API key configurada nos secrets do deploy.")

    chave_digitada = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-proj-...",
    )
    if chave_digitada:
        os.environ["OPENAI_API_KEY"] = chave_digitada

    modelo = st.text_input("Modelo", value=os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    os.environ["OPENAI_MODEL"] = modelo

    st.markdown(
        '<p class="small-note">A chave fica apenas nesta sessao local do Streamlit.</p>',
        unsafe_allow_html=True,
    )

col_form, col_preview = st.columns([1, 1], gap="large")

with col_form:
    st.markdown('<div class="section-title">Dados Fisico-Quimicos</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        fixed_acidity = st.number_input("Acidez fixa", value=7.8, step=0.1)
        volatile_acidity = st.number_input("Acidez volatil", value=0.58, step=0.01)
        citric_acid = st.number_input("Acido citrico", value=0.02, step=0.01)
        residual_sugar = st.number_input("Acucar residual", value=2.0, step=0.1)
        chlorides = st.number_input("Cloretos", value=0.073, step=0.001, format="%.3f")
        free_sulfur_dioxide = st.number_input("Dioxido de enxofre livre", value=9.0, step=1.0)

    with col_b:
        total_sulfur_dioxide = st.number_input("Dioxido de enxofre total", value=18.0, step=1.0)
        density = st.number_input("Densidade", value=0.9968, step=0.0001, format="%.4f")
        ph = st.number_input("pH", value=3.36, step=0.01)
        sulphates = st.number_input("Sulfatos", value=0.57, step=0.01)
        alcohol = st.number_input("Alcool", value=9.5, step=0.1)

    dados = {
        "fixed_acidity": fixed_acidity,
        "volatile_acidity": volatile_acidity,
        "citric_acid": citric_acid,
        "residual_sugar": residual_sugar,
        "chlorides": chlorides,
        "free_sulfur_dioxide": free_sulfur_dioxide,
        "total_sulfur_dioxide": total_sulfur_dioxide,
        "density": density,
        "ph": ph,
        "sulphates": sulphates,
        "alcohol": alcohol,
    }

    analisar = st.button("Analisar vinho", use_container_width=True)

with col_preview:
    st.markdown('<div class="section-title">Previa do Modelo</div>', unsafe_allow_html=True)
    previsao = prever_vinho_premium(**dados)
    dicas = buscar_dicas_sommelier(
        classe=previsao["classe"],
        probabilidade_premium=previsao["probabilidade_premium"],
        alcohol=alcohol,
        sulphates=sulphates,
    )

    label = "Linha premium" if previsao["eh_premium"] else "Linha padrao"
    st.markdown(
        f"""
        <div class="metric-card">
            <strong>Classificacao sugerida</strong>
            <h2>{label}</h2>
            <p>Probabilidade premium: {previsao["confianca_percentual"]:.2f}%</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="insight-box">
            <strong>Posicionamento</strong>
            <p>{dicas["posicionamento"]}</p>
            <strong>Harmonizacao</strong>
            <p>{dicas["harmonizacao"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

if analisar:
    if not os.getenv("OPENAI_API_KEY"):
        st.error("Informe a OpenAI API Key na barra lateral antes de gerar a resposta do agente.")
    else:
        pergunta = montar_pergunta(dados)
        with st.spinner("WineExpert-AI analisando o vinho..."):
            resposta_final, trace = rodar_agente_com_trace(pergunta)

        st.markdown('<div class="section-title">Resposta Final Para a Loja</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="result-box">{resposta_final}</div>',
            unsafe_allow_html=True,
        )

        with st.expander("Ver loop ReAct"):
            st.code(trace or "Sem trace capturado.", language="text")
