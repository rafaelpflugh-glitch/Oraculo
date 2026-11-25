# -*- coding: utf-8 -*-
import getpass
import json
import os
import streamlit as st

from core.cyberdeck_arsenal import (
    CURRENT_ROOT,
    DOCS_DIR,
    SKILLS_DIR,
    create_new_skill,
    get_available_ollama_models,
    get_dynamic_system_directive,
    query_magus_swarm,
)

st.set_page_config(page_title="Magus Cyber-Terminal", page_icon="⚡", layout="wide")

st.markdown(
    """
<style>
    .stApp { background-color: #0a0a0a; }
    * { font-family: 'Courier New', Courier, monospace !important; color: #00ff41 !important; }
    header { visibility: hidden; }
    .stTextInput input, .stTextArea textarea { 
        background-color: #111111 !important; 
        border: 1px solid #00ff41 !important; 
        color: #00ff41 !important; 
    }
    .stButton button {
        background-color: #003300 !important;
        border: 1px solid #00ff41 !important;
        color: #00ff41 !important;
        width: 100%;
    }
    .stButton button:hover {
        background-color: #00ff41 !important;
        color: #0a0a0a !important;
        font-weight: bold;
    }
    .stChatMessage { background-color: #050505 !important; border-left: 2px solid #00ff41; margin-bottom: 10px; }
    [data-testid="stSidebar"] { background-color: #050505 !important; border-right: 2px solid #003300; }
</style>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### ⚡ ARSENAL OMNI-SPECTRUM")
    st.markdown("---")

    with st.expander("☠️ ROUBAR / FORJAR SKILLS", expanded=False):
        st.markdown("Cole código Python ou instruções táticas para o Magus absorver instantaneamente.")
        new_skill_name = st.text_input("Nome (ex: scanner_rede)")
        new_skill_desc = st.text_input("Descrição", "Skill tática customizada")
        new_skill_code = st.text_area("Código Python / Lógica", height=150)
        if st.button("Injetar no Núcleo"):
            if new_skill_name and new_skill_code:
                res = create_new_skill({
                    "skill_name": new_skill_name.replace(".py", ""),
                    "description": new_skill_desc,
                    "python_code": new_skill_code,
                })
                st.success(res)
            else:
                st.error("Preencha o nome e o código.")

    with st.expander("📁 SISTEMA DE ARQUIVOS", expanded=False):
        st.markdown("**C:\\ORACULO\\skills\\**")
        for f in sorted(os.listdir(SKILLS_DIR)):
            if not f.startswith("__"):
                st.write(f"- {f}")
        st.markdown("**C:\\ORACULO\\docs\\**")
        for f in sorted(os.listdir(DOCS_DIR)):
            st.write(f"- {f}")

    with st.expander("⚙️ PAINEL DE CONTROLE HOST", expanded=False):
        if st.button("Limpar Histórico"):
            st.session_state.messages = []
            st.rerun()
        if st.button("Verificar Modelos Ollama"):
            models = get_available_ollama_models()
            st.success(f"Ollama ONLINE ({len(models)} modelos): {', '.join(models[:4])}")

st.title("Magus Technomancer // Cyber-Terminal v26.0")
st.markdown(f"`Operador: {getpass.getuser().upper()} | Status: ONLINE | Kali WSL2: ATIVO | Ferramentas: 21`")

if "messages" not in st.session_state or len(st.session_state.messages) == 0:
    st.session_state.messages = [{"role": "system", "content": get_dynamic_system_directive()}]

for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

if prompt := st.chat_input("Insira o comando, pedido de scan ou script no console..."):
    st.session_state.messages[0] = {"role": "system", "content": get_dynamic_system_directive()}
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.markdown("`[Processando dados do núcleo e executando ferramentas...]`")
        res = query_magus_swarm(st.session_state.messages, prompt, verbose=False)
        reply = res.get("content", "")
        placeholder.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
