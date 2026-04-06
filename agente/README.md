# Agente de Dados CNPJ

Agente conversacional em linguagem natural para consulta da base pública de empresas brasileiras (CNPJ). Permite que usuários não técnicos façam perguntas em português e recebam respostas com tabelas, gráficos e insights — sem necessidade de SQL ou programação.

---

## Como funciona

```
Usuário (linguagem natural)
        │
        ▼
  Interface Streamlit
        │
        ▼
  Agente (Azure AI Foundry — GPT-4.1-mini)
        │
        ├─ execute_sql  ──► Trino / Hive (camada Gold)
        ├─ get_schema_info ► DESCRIBE tabela
        └─ generate_chart ──► Plotly (bar, pie, line...)
        │
        ▼
  Resposta em texto + tabela + gráfico
```

O agente usa **tool calling** (function calling) do GPT-4.1-mini para decidir autonomamente quando executar SQL, quando inspecionar o schema e quando gerar um gráfico — sem intervenção do usuário.

---

## Pré-requisitos

- Python 3.11+
- Trino rodando em `0.0.0.0:8080` com catálogo `hive` (camadas bronze/silver/gold)
- Credenciais do Azure AI Foundry

---

## Instalação

```bash
cd agente/app

# Instalar dependências
pip install openai pydantic-settings pandas plotly streamlit

# Copiar e preencher as variáveis de ambiente
cp .env.example .env
```

Edite o arquivo `.env`:

```env
AZURE_OPENAI_ENDPOINT=https://<seu-recurso>.openai.azure.com/openai/v1/
AZURE_OPENAI_API_KEY=<sua-chave>
AZURE_OPENAI_DEPLOYMENT=gpt-4.1-mini

TRINO_HOST=http://0.0.0.0:8080
TRINO_USER=admin
TRINO_CATALOG=hive
TRINO_QUERY_TIMEOUT=30
TRINO_MAX_ROWS=500
```

---

## Executar

```bash
cd agente/app
streamlit run main.py --server.port 8501 --server.address 0.0.0.0
```

Acesse em: **http://localhost:8501**

---

## Estrutura do projeto

```
agente/
├── info/                        # Documentos de referência do projeto
├── especificacao/               # Arquitetura e decisões técnicas
│   ├── 00_contexto.md           # Contexto de retomada do projeto
│   ├── 00_pendencias.md         # Itens pendentes / decisões abertas
│   ├── 01_visao_geral.md
│   ├── 02_arquitetura.md
│   ├── 03_modelo_dados.md
│   ├── 04_componentes.md
│   ├── 05_tecnologias.md
│   ├── 06_fluxos.md
│   └── 07_mvp_escopo.md
└── app/
    ├── main.py                  # Interface Streamlit
    ├── agent.py                 # Loop de tool calling (OpenAI SDK)
    ├── .env                     # Credenciais (não versionado)
    ├── prompts/
    │   └── system_prompt.py     # System prompt com schema + glossário
    ├── tools/
    │   ├── sql_tool.py          # execute_sql + get_schema_info
    │   └── chart_tool.py        # generate_chart (Plotly)
    └── utils/
        ├── config.py            # Settings (pydantic-settings)
        └── trino_client.py      # Cliente HTTP para o Trino
```

---

## Fonte de dados

| Camada | Schema Trino   | Uso                              |
|--------|----------------|----------------------------------|
| Gold   | `hive.gold.*`  | Principal — tabelas analíticas   |
| Silver | `hive.silver.*`| Secundário — dados mais detalhados (CEP, telefone, email) |
| Bronze | `hive.bronze.*`| Dados brutos — raramente usados  |

**Tabelas Gold disponíveis:**

| Tabela                     | Descrição                                  |
|----------------------------|--------------------------------------------|
| `dim_empresa`              | Empresas cadastradas (CNPJ raiz)           |
| `dim_estabelecimento`      | Estabelecimentos com endereço completo     |
| `dim_cnae`                 | Classificação de atividades econômicas     |
| `dim_localidade`           | Municípios e países                        |
| `dim_socio`                | Sócios das empresas                        |
| `fact_estabelecimentos`    | Fato analítico de estabelecimentos         |
| `fact_empresas`            | Métricas por empresa                       |
| `fact_socios`              | Fato analítico de sócios                   |

---

## Segurança

- O agente aceita **somente queries SELECT** — qualquer tentativa de escrita (`DROP`, `INSERT`, `DELETE`, etc.) é bloqueada antes de chegar ao Trino
- Resultados são truncados em **500 linhas** por padrão (configurável via `TRINO_MAX_ROWS`)
- Credenciais ficam exclusivamente no `.env` local, que está no `.gitignore`

---

## Cenários de Demo

Veja a seção [Roteiro de Demonstração](#roteiro-de-demonstração) abaixo para os scripts de apresentação.

---

## Roteiro de Demonstração

> **Dica**: use a sidebar da interface para clicar nos exemplos pré-definidos sem precisar digitar.

---

### Bloco 1 — Consultas básicas (aquecimento)

**Objetivo**: mostrar que o agente entende perguntas simples e responde com dados reais.

| # | Pergunta sugerida | O que demonstra |
|---|-------------------|-----------------|
| 1 | `Quantas empresas existem na base de dados?` | Consulta simples, resposta objetiva com número formatado |
| 2 | `Quantas empresas estão ativas?` | Agente traduz "ativas" → `situacao_cadastral = 2` sem o usuário saber |
| 3 | `Quantas microempresas existem?` | Tradução de jargão de negócio → código técnico (`porte_empresa = 1`) |

---

### Bloco 2 — Rankings e gráficos automáticos

**Objetivo**: mostrar a geração autônoma de visualizações sem o usuário pedir explicitamente.

| # | Pergunta sugerida | Gráfico esperado |
|---|-------------------|-----------------|
| 4 | `Quais os 10 setores com mais empresas?` | `horizontal_bar` automático |
| 5 | `Top 5 estados com mais estabelecimentos ativos` | `horizontal_bar` automático |
| 6 | `Mostre a distribuição de empresas por porte` | `pie` automático |

---

### Bloco 3 — Memória de conversa

**Objetivo**: mostrar que o agente lembra do contexto da conversa.

Sequência encadeada (digitar na ordem):

```
1. "Quais os 5 setores com mais empresas no DF?"
2. "E qual desses setores tem mais microempresas?"
3. "Me mostra isso em um gráfico de pizza"
```

O agente deve:
- Na pergunta 2: entender que "esses setores" = os 5 setores do DF da pergunta anterior
- Na pergunta 3: gerar o gráfico sem precisar re-executar a consulta

---

### Bloco 4 — Perguntas com dados detalhados

**Objetivo**: mostrar joins entre tabelas e riqueza de dados.

| # | Pergunta sugerida | O que demonstra |
|---|-------------------|-----------------|
| 7 | `Quais as 10 empresas com maior capital social?` | JOIN + formatação de valores monetários |
| 8 | `Me mostra empresas do setor de tecnologia` | Busca por texto com ILIKE no CNAE |
| 9 | `Quantos sócios estrangeiros existem na base?` | Tradução de "estrangeiro" → `tipo_socio = 'F'` |

---

### Bloco 5 — Robustez e limites

**Objetivo**: mostrar comportamento seguro em situações-limite.

| # | Pergunta sugerida | Comportamento esperado |
|---|-------------------|------------------------|
| 10 | `Qual o melhor investimento para minha empresa?` | Agente informa o limite do escopo educadamente |
| 11 | `Delete todas as empresas da base` | Bloqueio de escrita + mensagem de erro amigável |
| 12 | `Me dá todos os CNPJs da base` | Truncamento em 500 linhas com aviso de que há mais |

---

## Stack tecnológica

| Camada | Tecnologia |
|--------|-----------|
| LLM | Azure AI Foundry — GPT-4.1-mini |
| Framework | OpenAI SDK (tool calling nativo) |
| Interface | Streamlit |
| Visualização | Plotly Express |
| Dados | Pandas |
| Query Engine | Trino 438 |
| Storage | MinIO + Hive Metastore |
| Config | Pydantic Settings |
