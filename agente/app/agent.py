import json
from openai import OpenAI
from utils.config import settings
from prompts.system_prompt import SYSTEM_PROMPT
from tools.sql_tool import execute_sql, get_schema_info
from tools.chart_tool import generate_chart

# ---------------------------------------------------------------------------
# Cliente OpenAI (Azure AI Foundry)
# ---------------------------------------------------------------------------
client = OpenAI(
    base_url=settings.azure_openai_endpoint,
    api_key=settings.azure_openai_api_key,
)

# ---------------------------------------------------------------------------
# Definição das tools no formato OpenAI function calling
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_sql",
            "description": (
                "Executa uma query SQL SELECT no Trino (catálogo hive) e retorna o resultado. "
                "Use hive.gold.* para consultas analíticas. "
                "Inclua LIMIT quando não souber o volume. "
                "Apenas SELECT é permitido."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Query SQL SELECT completa e válida para o Trino.",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_schema_info",
            "description": (
                "Retorna as colunas e tipos de uma tabela. "
                "Use quando precisar confirmar nomes de colunas antes de gerar SQL. "
                "Formato: hive.schema.tabela (ex: hive.gold.dim_empresa)"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "table_fullname": {
                        "type": "string",
                        "description": "Nome completo da tabela: hive.schema.tabela",
                    }
                },
                "required": ["table_fullname"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_chart",
            "description": (
                "Gera um gráfico interativo com os dados da última query SQL executada. "
                "Chame APÓS execute_sql ter retornado dados. "
                "Use quando o usuário pedir um gráfico, ou quando o resultado for um ranking/distribuição que se beneficie de visualização."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "chart_type": {
                        "type": "string",
                        "enum": ["bar", "horizontal_bar", "line", "pie", "scatter"],
                        "description": "Tipo do gráfico. Use horizontal_bar para categorias com nomes longos ou muitos itens. Use pie para proporções. Use line para séries temporais.",
                    },
                    "x_column": {
                        "type": "string",
                        "description": "Nome exato da coluna para o eixo X (ou fatias no pie).",
                    },
                    "y_column": {
                        "type": "string",
                        "description": "Nome exato da coluna para o eixo Y (ou valores no pie).",
                    },
                    "title": {
                        "type": "string",
                        "description": "Título descritivo e legível do gráfico em português.",
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "Limita aos N primeiros registros. Padrão: 20.",
                    },
                },
                "required": ["chart_type", "x_column", "y_column", "title"],
            },
        },
    },
]

# Mapa nome → função Python
TOOL_MAP = {
    "execute_sql": execute_sql,
    "get_schema_info": get_schema_info,
    "generate_chart": generate_chart,
}

# ---------------------------------------------------------------------------
# Loop do agente
# ---------------------------------------------------------------------------
def chat(user_message: str, history: list[dict]) -> tuple[str, list[dict]]:
    """
    Recebe a mensagem do usuário e o histórico de conversa.
    Executa o loop de tool calling até obter a resposta final.
    Retorna (resposta_texto, historico_atualizado).

    history: lista de dicts {"role": "user"|"assistant", "content": "..."}
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    max_iterations = 8  # evita loop infinito

    for _ in range(max_iterations):
        response = client.chat.completions.create(
            model=settings.azure_openai_deployment,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0,
        )

        msg = response.choices[0].message

        # Se o modelo chamou uma ou mais tools
        if msg.tool_calls:
            # Adiciona a mensagem do assistente (com tool_calls) ao contexto
            messages.append(msg)

            # Executa cada tool call e adiciona o resultado
            for tool_call in msg.tool_calls:
                fn_name = tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments)

                if fn_name in TOOL_MAP:
                    result = TOOL_MAP[fn_name](**fn_args)
                else:
                    result = json.dumps({"error": f"Tool '{fn_name}' não encontrada."})

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                })

        # Resposta final — sem tool calls
        else:
            answer = msg.content or ""

            # Atualiza histórico (sem o system prompt)
            updated_history = history + [
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": answer},
            ]

            return answer, updated_history

    # Fallback se atingir o limite de iterações
    fallback = "Não consegui processar sua solicitação. Por favor, tente reformular a pergunta."
    updated_history = history + [
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": fallback},
    ]
    return fallback, updated_history
