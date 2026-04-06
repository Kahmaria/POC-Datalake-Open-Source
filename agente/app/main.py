import sys
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, ".")
from agent import chat

# ---------------------------------------------------------------------------
# Configuração da página
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Agente de Dados CNPJ",
    page_icon="🏢",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Inicializa estado da sessão
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("🏢 Agente CNPJ")
    st.caption("Faça perguntas em linguagem natural sobre empresas brasileiras.")
    st.divider()

    st.markdown("**Exemplos de perguntas:**")
    exemplos = [
        "Quantas empresas ativas existem?",
        "Quais os 10 setores com mais empresas?",
        "Distribuição de empresas por porte",
        "Top 5 estados com mais estabelecimentos",
        "Empresas com maior capital social",
        "Quantas microempresas existem?",
    ]
    for ex in exemplos:
        if st.button(ex, use_container_width=True, key=f"ex_{ex}"):
            st.session_state["input_prefill"] = ex

    st.divider()
    if st.button("🗑️ Limpar conversa", use_container_width=True):
        st.session_state.history = []
        st.session_state.messages = []
        st.rerun()

# ---------------------------------------------------------------------------
# Cabeçalho
# ---------------------------------------------------------------------------
st.title("🏢 Agente de Dados — CNPJ Brasil")
st.caption("Consulte dados de empresas brasileiras usando linguagem natural.")

# ---------------------------------------------------------------------------
# Exibe histórico de mensagens
# ---------------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "dataframe" in msg:
            st.dataframe(msg["dataframe"], use_container_width=True, hide_index=True)
        if "figure" in msg:
            st.plotly_chart(msg["figure"], use_container_width=True)

# ---------------------------------------------------------------------------
# Input do usuário
# ---------------------------------------------------------------------------
prefill = st.session_state.pop("input_prefill", "")
user_input = st.chat_input("Faça uma pergunta sobre empresas brasileiras...") or prefill

if user_input:
    # Exibe mensagem do usuário
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Processa resposta do agente
    with st.chat_message("assistant"):
        with st.spinner("Consultando dados..."):
            resposta, st.session_state.history = chat(user_input, st.session_state.history)

        st.markdown(resposta)

        # Recupera dados e figura gerados pelo agente
        import tools.sql_tool as sql_module
        import tools.chart_tool as chart_module

        df = sql_module.last_df
        fig = chart_module.last_figure

        msg_entry = {"role": "assistant", "content": resposta}

        # Renderiza gráfico autônomo (gerado pelo agente via generate_chart)
        if fig is not None:
            st.plotly_chart(fig, use_container_width=True)
            msg_entry["figure"] = fig
            chart_module.last_figure = None  # reseta para o próximo turno

        # Exibe tabela se houver dados e o agente NÃO gerou gráfico
        elif df is not None and not df.empty and len(df) > 1:
            st.dataframe(df, use_container_width=True, hide_index=True)
            msg_entry["dataframe"] = df

            # Botões de gráfico rápido como fallback (resultado sem gráfico automático)
            if len(df.columns) == 2:
                col_cat, col_val = df.columns[0], df.columns[1]
                if pd.api.types.is_numeric_dtype(df[col_val]):
                    st.markdown("**Visualizar como:**")
                    c1, c2, c3 = st.columns(3)
                    key = len(st.session_state.messages)
                    with c1:
                        if st.button("📊 Barras", key=f"bar_{key}"):
                            fig = px.bar(df, x=col_cat, y=col_val, title=f"{col_val} por {col_cat}")
                            st.plotly_chart(fig, use_container_width=True)
                    with c2:
                        if st.button("🥧 Pizza", key=f"pie_{key}"):
                            fig = px.pie(df, names=col_cat, values=col_val, title=f"Distribuição por {col_cat}")
                            st.plotly_chart(fig, use_container_width=True)
                    with c3:
                        if st.button("📈 Linha", key=f"line_{key}"):
                            fig = px.line(df, x=col_cat, y=col_val, title=f"{col_val} por {col_cat}", markers=True)
                            st.plotly_chart(fig, use_container_width=True)

        st.session_state.messages.append(msg_entry)
