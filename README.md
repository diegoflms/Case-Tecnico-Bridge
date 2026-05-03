# Bridge & Co. — Case Técnico

Solução desenvolvida para o case técnico do Programa de Estágio da Bridge & Co., com foco em dados, automação e uso consciente de IA.

A aplicação consolida dados mensais de vendas de uma rede fictícia de postos de combustível, normaliza os nomes dos produtos, coleta preços médios de referência via web, estima volume vendido em litros e resume os relatos dos gerentes usando IA.

## Funcionalidades

- Leitura automática dos arquivos de vendas (`.csv`) e e-mails dos gerentes (`.txt`).
- Normalização de nomes inconsistentes de produtos para nomes canônicos.
- Coleta automática de preços médios via scraping de uma página HTML.
- Cálculo de volume estimado vendido em litros.
- Resumo estruturado dos e-mails dos gerentes com IA.
- Geração automática dos arquivos finais exigidos pelo case.
- Dashboard em Streamlit com indicadores, gráficos, rankings e tabelas.

## Estrutura do projeto

```text
bridge/
├── app.py
├── main.py
├── src/
│   ├── load_data.py
│   ├── normalize_sales.py
│   ├── scrape_prices.py
│   ├── summarize_emails.py
│   ├── consolidate.py
│   └── utils.py
├── data/
│   ├── input/
│   │   ├── emails/
│   │   └── sales/
│   └── output/
├── requirements.txt
├── README.md
└── .env
```

## Instalação

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Configuração da API de IA

Crie um arquivo `secrets.toml` dentro da pasta `.streamlit` na raiz do projeto com a chave da OpenAI:

```env
OPENAI_API_KEY = "sua_chave_aqui"
```

## Como rodar

Execute o dashboard:

```bash
streamlit run app.py
```

## Saídas geradas

Os arquivos finais são salvos em `data/output/`:

```text
vendas_consolidadas_marco2025.csv
resumo_gerentes_marco2025.csv
ranking_faturamento_marco2025.csv
```

### `vendas_consolidadas_marco2025.csv`

Contém as vendas normalizadas e enriquecidas com preço médio e volume estimado:

```text
data, filial_id, filial_nome, produto_canonico, valor_total_brl, preco_medio_litro_brl, volume_estimado_litros
```

### `resumo_gerentes_marco2025.csv`

Contém uma linha por filial com o resumo estruturado do e-mail:

```text
filial_id, filial_nome, resumo, destaques, alertas, sentimento_geral
```

### `ranking_faturamento_marco2025.csv`

Contém o ranking de faturamento por filial e produto.

## Decisões técnicas

A solução foi organizada em módulos para separar responsabilidades:

- `load_data.py`: leitura dos arquivos de entrada.
- `normalize_sales.py`: normalização dos nomes dos produtos.
- `scrape_prices.py`: coleta automática dos preços de referência.
- `summarize_emails.py`: resumo dos e-mails usando IA.
- `consolidate.py`: orquestração do pipeline e geração das saídas.
- `app.py`: interface Streamlit para apresentação dos resultados.

Essa separação facilita manutenção, testes e evolução da solução.