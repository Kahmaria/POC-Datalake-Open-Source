import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Figura mais recente gerada — lida pelo main.py para renderização
last_figure = None

# Paleta principal: cores saturadas e de alto contraste
COLORS = [
    "#1f77b4",  # azul
    "#ff7f0e",  # laranja
    "#2ca02c",  # verde
    "#d62728",  # vermelho
    "#9467bd",  # roxo
    "#8c564b",  # marrom
    "#e377c2",  # rosa
    "#17becf",  # ciano
    "#bcbd22",  # amarelo-verde
    "#7f7f7f",  # cinza
]


def generate_chart(
    chart_type: str,
    x_column: str,
    y_column: str,
    title: str,
    top_n: int = 20,
) -> str:
    """
    Gera um gráfico interativo a partir dos dados da última query SQL executada.
    Deve ser chamada APÓS execute_sql ter retornado dados.

    Parâmetros:
    - chart_type: tipo do gráfico — "bar", "horizontal_bar", "line", "pie", "scatter"
    - x_column: nome da coluna para o eixo X (ou fatias no caso de pie)
    - y_column: nome da coluna para o eixo Y (ou valores no caso de pie)
    - title: título descritivo do gráfico
    - top_n: limita aos N primeiros registros para legibilidade (padrão: 20)

    Retorna "chart_ready" em caso de sucesso ou JSON com erro.
    """
    global last_figure

    # Importa o DataFrame da última query
    import tools.sql_tool as sql_module
    df: pd.DataFrame | None = sql_module.last_df

    if df is None or df.empty:
        return json.dumps({
            "error": "Nenhum dado disponível. Execute uma query SQL antes de gerar o gráfico."
        })

    # Valida colunas
    missing = [c for c in [x_column, y_column] if c not in df.columns]
    if missing:
        available = list(df.columns)
        return json.dumps({
            "error": f"Coluna(s) não encontrada(s): {missing}. Colunas disponíveis: {available}"
        })

    # Limita ao top_n
    if top_n and len(df) > top_n:
        df = df.head(top_n)

    # Auto-converte bar → horizontal_bar quando os labels do eixo X são longos
    if chart_type == "bar":
        avg_label_len = df[x_column].astype(str).str.len().mean()
        if avg_label_len > 20 or len(df) > 6:
            chart_type = "horizontal_bar"

    try:
        if chart_type == "bar":
            fig = px.bar(
                df, x=x_column, y=y_column, title=title,
                labels={x_column: x_column.replace("_", " ").title(),
                        y_column: y_column.replace("_", " ").title()},
                color=x_column,
                color_discrete_sequence=COLORS,
            )
            fig.update_layout(xaxis_tickangle=-45, showlegend=False)

        elif chart_type == "horizontal_bar":
            # Ordena do maior para o menor
            df = df.sort_values(by=y_column, ascending=True)
            fig = px.bar(
                df, x=y_column, y=x_column, orientation="h", title=title,
                labels={x_column: x_column.replace("_", " ").title(),
                        y_column: y_column.replace("_", " ").title()},
                color=x_column,
                color_discrete_sequence=COLORS,
            )
            fig.update_layout(showlegend=False)

        elif chart_type == "line":
            fig = px.line(
                df, x=x_column, y=y_column, title=title, markers=True,
                labels={x_column: x_column.replace("_", " ").title(),
                        y_column: y_column.replace("_", " ").title()},
                color_discrete_sequence=[COLORS[0]],
            )
            fig.update_traces(line_width=2.5, marker_size=8)

        elif chart_type == "pie":
            fig = px.pie(
                df, names=x_column, values=y_column, title=title,
                color_discrete_sequence=COLORS,
            )
            fig.update_traces(
                textposition="outside",
                textinfo="percent+label",
                textfont=dict(family="Arial Black, Arial", size=11, color="#000000"),
            )
            fig.update_layout(
                showlegend=False,
                margin=dict(l=80, r=80, t=60, b=80),
            )

        elif chart_type == "scatter":
            fig = px.scatter(
                df, x=x_column, y=y_column, title=title,
                labels={x_column: x_column.replace("_", " ").title(),
                        y_column: y_column.replace("_", " ").title()},
                color_discrete_sequence=[COLORS[0]],
            )
            fig.update_traces(marker_size=9)

        else:
            return json.dumps({
                "error": f"Tipo '{chart_type}' inválido. Use: bar, horizontal_bar, line, pie, scatter"
            })

        label_font = dict(family="Arial Black, Arial", size=12, color="#000000")

        fig.update_layout(
            title_font_size=16,
            title_font_color="#000000",
            plot_bgcolor="#f8f9fa",
            paper_bgcolor="white",
            margin=dict(l=40, r=40, t=60, b=40),
            font=dict(family="Arial", size=12, color="#000000"),
            xaxis=dict(
                gridcolor="#e0e0e0",
                linecolor="#cccccc",
                tickfont=label_font,
                title_font=label_font,
            ),
            yaxis=dict(
                gridcolor="#e0e0e0",
                linecolor="#cccccc",
                tickfont=label_font,
                title_font=label_font,
            ),
        )

        last_figure = fig
        return "chart_ready"

    except Exception as e:
        return json.dumps({"error": f"Erro ao gerar gráfico: {str(e)}"})
