# -*- coding: utf-8 -*-
import json
import os
import sqlite3
import pandas as pd
import streamlit as st

from core.cyberdeck_arsenal import (
    CURRENT_ROOT,
    LEDGER_PATH,
    TELEMETRY_DB_PATH,
    get_system_health,
    verify_ledger_integrity,
)

st.set_page_config(
    page_title="sIC mAGUS // Cyberdeck Telemetry HUD",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main { background-color: #0d0d0d; color: #00ff66; font-family: 'Courier New', Courier, monospace; }
    .stMetric { background-color: #161616; border: 1px solid #7b2cbf; padding: 10px; border-radius: 5px; }
    h1, h2, h3 { color: #9d4edd !important; font-family: 'Courier New', Courier, monospace; }
    </style>
""",
    unsafe_allow_html=True,
)

st.title("⚡ sIC mAGUS tECHNOMANCER // TELEMETRY HUD")
st.markdown("---")

st.sidebar.markdown("### 🎛️ CONTROLE OPERACIONAL")
nav = st.sidebar.radio(
    "Selecione o Subsistema:",
    ["Visão Geral & Métricas", "Telemetria SQLite (Bancada/Sensores)", "Sentry Ledger (Livro-Razão)", "Inspeção de Sandbox"],
)

if nav == "Visão Geral & Métricas":
    col1, col2, col3 = st.columns(3)

    tables_count = 0
    if os.path.exists(TELEMETRY_DB_PATH):
        try:
            conn = sqlite3.connect(TELEMETRY_DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables_count = cur.fetchone()[0]
            conn.close()
        except Exception:
            pass

    led = verify_ledger_integrity()
    col1.metric("Tabelas de Telemetria", tables_count, "Ativo no SQLite")
    col2.metric("Blocos Criptográficos", led.get("blocks", 0), "Sentry Ledger SHA-256")
    col3.metric("Status da Sandbox", "ONLINE", CURRENT_ROOT)

    st.markdown("### 📊 Saúde em Tempo Real")
    if st.button("Coletar Telemetria Agora"):
        st.code(get_system_health())
    else:
        st.info("O pipeline analítico global e o motor de IA local estão operando em paridade com o terminal CLI.")

elif nav == "Telemetria SQLite (Bancada/Sensores)":
    st.subheader("📡 Logs de Sensores e Telemetria de Bancada")
    if os.path.exists(TELEMETRY_DB_PATH):
        try:
            conn = sqlite3.connect(TELEMETRY_DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables = [t[0] for t in cur.fetchall()]

            if tables:
                selected_table = st.selectbox("Selecione a Tabela de Telemetria:", tables)
                df = pd.read_sql_query(f"SELECT * FROM {selected_table} ORDER BY id DESC LIMIT 100", conn)
                st.dataframe(df, use_container_width=True)

                if "valor" in df.columns and len(df) > 0:
                    st.markdown("### Gráfico de Variação de Valores")
                    st.line_chart(df[["valor"]])
            else:
                st.warning("Nenhuma tabela encontrada no banco SQLite.")
            conn.close()
        except Exception as e:
            st.error(f"Erro ao ler banco de dados: {e}")
    else:
        st.warning("Banco de dados SQLite (`magus_telemetry.db`) não inicializado.")

elif nav == "Sentry Ledger (Livro-Razão)":
    st.subheader("🔒 Auditoria Criptográfica de Ações")
    led = verify_ledger_integrity()
    st.caption(led.get("message", ""))
    if os.path.exists(LEDGER_PATH):
        ledger_data = []
        with open(LEDGER_PATH, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    ledger_data.append(json.loads(line.strip()))
                except Exception:
                    pass
        if ledger_data:
            df_ledger = pd.DataFrame(ledger_data)
            st.dataframe(df_ledger, use_container_width=True)
        else:
            st.info("Ledger vazio.")
    else:
        st.warning("Nenhum arquivo de ledger encontrado.")

elif nav == "Inspeção de Sandbox":
    st.subheader("📂 Arquivos na Raiz Operacional")
    files = sorted(os.listdir(CURRENT_ROOT))
    file_list = [
        {"Arquivo": f, "Tamanho (KB)": round(os.path.getsize(os.path.join(CURRENT_ROOT, f)) / 1024, 2)}
        for f in files
        if os.path.isfile(os.path.join(CURRENT_ROOT, f))
    ]
    st.table(pd.DataFrame(file_list))
