import sys
import pandas as pd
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
if "last_df" not in st.session_state:
    st.session_state.last_df = None
if "pending_chart" not in st.session_state:
    st.session_state.pending_chart = None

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
# Botões de gráfico rápido — renderizados FORA do bloco de processamento
# para persistirem após o clique (re-render do Streamlit)
# ---------------------------------------------------------------------------
df_buttons = st.session_state.last_df
if df_buttons is not None and not df_buttons.empty and len(df_buttons.columns) == 2:
    col_cat, col_val = df_buttons.columns[0], df_buttons.columns[1]
    if pd.api.types.is_numeric_dtype(df_buttons[col_val]):
        import tools.chart_tool as chart_module

        st.markdown("**Visualizar como:**")
        c1, c2, c3 = st.columns(3)
        key_suffix = len(st.session_state.messages)

        with c1:
            if st.button("📊 Barras", key=f"btn_bar_{key_suffix}"):
                chart_module.last_df = df_buttons  # garante que chart_tool usa o df correto
                import tools.sql_tool as sql_module
                sql_module.last_df = df_buttons
                chart_module.generate_chart("bar", col_cat, col_val, f"{col_val} por {col_cat}")
                if chart_module.last_figure:
                    st.session_state.pending_chart = chart_module.last_figure
                    chart_module.last_figure = None
                    st.session_state.last_df = None
                    st.rerun()
        with c2:
            if st.button("🥧 Pizza", key=f"btn_pie_{key_suffix}"):
                import tools.sql_tool as sql_module
                sql_module.last_df = df_buttons
                chart_module.generate_chart("pie", col_cat, col_val, f"Distribuição por {col_cat}")
                if chart_module.last_figure:
                    st.session_state.pending_chart = chart_module.last_figure
                    chart_module.last_figure = None
                    st.session_state.last_df = None
                    st.rerun()
        with c3:
            if st.button("📈 Linha", key=f"btn_line_{key_suffix}"):
                import tools.sql_tool as sql_module
                sql_module.last_df = df_buttons
                chart_module.generate_chart("line", col_cat, col_val, f"{col_val} por {col_cat}")
                if chart_module.last_figure:
                    st.session_state.pending_chart = chart_module.last_figure
                    chart_module.last_figure = None
                    st.session_state.last_df = None
                    st.rerun()

# Exibe gráfico gerado pelo botão (após rerun)
if st.session_state.pending_chart is not None:
    with st.chat_message("assistant"):
        st.plotly_chart(st.session_state.pending_chart, use_container_width=True)
    st.session_state.pending_chart = None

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

        # Renderiza gráfico gerado pelo agente via generate_chart
        if fig is not None:
            st.plotly_chart(fig, use_container_width=True)
            msg_entry["figure"] = fig
            chart_module.last_figure = None
            st.session_state.last_df = None  # sem botões após gráfico automático

        # Exibe tabela e habilita botões de gráfico rápido
        elif df is not None and not df.empty and len(df) > 1:
            st.dataframe(df, use_container_width=True, hide_index=True)
            msg_entry["dataframe"] = df
            # Salva no session_state para os botões persistirem após re-render
            if len(df.columns) == 2 and pd.api.types.is_numeric_dtype(df[df.columns[1]]):
                st.session_state.last_df = df
            else:
                st.session_state.last_df = None
        else:
            st.session_state.last_df = None

        st.session_state.messages.append(msg_entry)

    # Rerun para que o bloco de botões (renderizado antes deste bloco) seja
    # exibido imediatamente com o last_df recém-salvo
    st.rerun()
