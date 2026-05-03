# Este arquivo é o ponto de entrada da aplicação Streamlit. Ele carrega os dados consolidados, os resumos dos e-mails e os preços de referência, e apresenta tudo em um dashboard interativo.

from pathlib import Path
import pandas as pd
import streamlit as st

from src.consolidate import run_pipeline, SALES_OUTPUT_FILE, EMAIL_SUMMARY_OUTPUT_FILE, SALES_RANKING_OUTPUT_FILE
from src.scrape_prices import scrape_prices

# Configuração da página
st.set_page_config(
		page_title="Bridge & Co. | Case Técnico",
		page_icon="⛽",
		layout="wide",
)

#Path
SALES_FOLDER = Path("data/input/sales")
EMAILS_FOLDER = Path("data/input/emails")
OUTPUT_FOLDER = Path("data/output")
SALES_OUTPUT_PATH = OUTPUT_FOLDER / SALES_OUTPUT_FILE
EMAIL_SUMMARY_OUTPUT_PATH = OUTPUT_FOLDER / EMAIL_SUMMARY_OUTPUT_FILE
SALES_RANKING_OUTPUT_PATH = OUTPUT_FOLDER / SALES_RANKING_OUTPUT_FILE

# Helper functions
@st.cache_data(show_spinner=False)
def load_reference_prices() -> pd.DataFrame:
		"""
		Load reference prices from the HTML source.
		"""
		return scrape_prices()

@st.cache_data(show_spinner=False)
def load_csv_file(file_path: Path) -> pd.DataFrame:
		"""
		Load a CSV file from disk.
		"""
		return pd.read_csv(file_path)

def output_files_exist() -> bool:
		"""
		Check whether the expected output files already exist.
		"""
		return (
				SALES_OUTPUT_PATH.exists()
				and EMAIL_SUMMARY_OUTPUT_PATH.exists()
				and SALES_RANKING_OUTPUT_PATH.exists()
		)

def format_brl(value: float) -> str:
		"""
		Format a numeric value as Brazilian currency.
		"""
		return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def format_liters(value: float) -> str:
		"""
		Format a numeric value as liters.
		"""
		return f"{value:,.0f} L".replace(",", ".")

def build_branch_summary(consolidated_sales: pd.DataFrame) -> pd.DataFrame:
		"""
		Build a branch-level summary table.
		"""
		return (
				consolidated_sales
				.groupby(["filial_id", "filial_nome"], as_index=False)
				.agg(
						faturamento_total_brl=("valor_total_brl", "sum"),
						volume_estimado_litros=("volume_estimado_litros", "sum"),
				)
				.sort_values("faturamento_total_brl", ascending=False)
		)

def build_product_summary(consolidated_sales: pd.DataFrame) -> pd.DataFrame:
		"""
		Build a product-level summary table.
		"""
		return (
				consolidated_sales
				.groupby("produto_canonico", as_index=False)
				.agg(
						faturamento_total_brl=("valor_total_brl", "sum"),
						volume_estimado_litros=("volume_estimado_litros", "sum"),
				)
				.sort_values("faturamento_total_brl", ascending=False)
		)

def convert_df_to_csv_bytes(df: pd.DataFrame) -> bytes:
		"""
		Convert a DataFrame to CSV bytes for Streamlit download buttons.
		"""
		return df.to_csv(index=False).encode("utf-8")

# Header
st.title("⛽ Bridge & Co. | Dashboard de Desempenho da Rede")
st.markdown(
		"""
		Esta aplicação consolida os dados mensais das filiais, normaliza os nomes dos produtos,
		coleta preços médios de referência via web, estima o volume vendido em litros e resume
		os e-mails dos gerentes com IA.
		"""
)

# Carregar dados
consolidated_sales = load_csv_file(SALES_OUTPUT_PATH)
email_summaries = load_csv_file(EMAIL_SUMMARY_OUTPUT_PATH)
sales_ranking = load_csv_file(SALES_RANKING_OUTPUT_PATH)
reference_prices = load_reference_prices()

# Preparação dos dados
consolidated_sales["data"] = pd.to_datetime(consolidated_sales["data"], errors="coerce")

branch_summary = build_branch_summary(consolidated_sales)
product_summary = build_product_summary(consolidated_sales)

total_revenue = consolidated_sales["valor_total_brl"].sum()
total_volume = consolidated_sales["volume_estimado_litros"].sum()
total_branches = consolidated_sales["filial_id"].nunique()
total_products = consolidated_sales["produto_canonico"].nunique()

top_branch = branch_summary.iloc[0]
top_product = product_summary.iloc[0]

# Texto abaixo do header
st.subheader("Resumo executivo")

col1, col2, col3, col4 = st.columns(4)
with col1:
	st.metric("Faturamento total", format_brl(total_revenue))
with col2:
	st.metric("Volume estimado", format_liters(total_volume))
with col3:
	st.metric("Filiais analisadas", total_branches)
with col4:
	st.metric("Produtos normalizados", total_products)

col5, col6 = st.columns(2)
with col5:
	st.info(
		f"**Filial com maior faturamento:** "
		f"{top_branch['filial_nome']} ({format_brl(top_branch['faturamento_total_brl'])})"
	)
with col6:
	st.info(
		f"**Produto com maior faturamento:** "
		f"{top_product['produto_canonico']} ({format_brl(top_product['faturamento_total_brl'])})"
	)

# Tabs
tab_overview, tab_sales, tab_emails, tab_prices, tab_outputs = st.tabs(
	[
		"Visão geral",
		"Vendas consolidadas",
		"Resumo dos gerentes",
		"Preços de referência",
		"Arquivos finais",
	]
)

# Tab Visão Geral
with tab_overview:
	st.subheader("Ranking de faturamento por filial")
	branch_chart_data = branch_summary.set_index("filial_nome")[
		["faturamento_total_brl"]
	]
	st.bar_chart(branch_chart_data)
	st.dataframe(
		branch_summary.assign(
			faturamento_total_brl=branch_summary["faturamento_total_brl"].map(format_brl),
			volume_estimado_litros=branch_summary["volume_estimado_litros"].map(format_liters),
		),
		use_container_width=True,
		hide_index=True,
	)

	st.divider()

	st.subheader("Faturamento por produto")
	product_chart_data = product_summary.set_index("produto_canonico")[
		["faturamento_total_brl"]
	]
	st.bar_chart(product_chart_data)
	st.dataframe(
		product_summary.assign(
			faturamento_total_brl=product_summary["faturamento_total_brl"].map(format_brl),
			volume_estimado_litros=product_summary["volume_estimado_litros"].map(format_liters),
		),
		use_container_width=True,
		hide_index=True,
	)

	st.divider()

	st.subheader("Ranking detalhado por filial e produto")
	ranking_display = sales_ranking.copy()
	ranking_display["valor_total_brl"] = ranking_display["valor_total_brl"].map(format_brl)
	ranking_display["volume_estimado_litros"] = ranking_display["volume_estimado_litros"].map(format_liters)
	st.dataframe(
		ranking_display,
		use_container_width=True,
		hide_index=True,
	)

# Tab Vendas Consolidadas
with tab_sales:
	st.subheader("Tabela consolidada de vendas")

	selected_branches = st.multiselect(
		"Filtrar por filial",
		options=sorted(consolidated_sales["filial_nome"].unique()),
		default=sorted(consolidated_sales["filial_nome"].unique()),
	)
	selected_products = st.multiselect(
		"Filtrar por produto",
		options=sorted(consolidated_sales["produto_canonico"].unique()),
		default=sorted(consolidated_sales["produto_canonico"].unique()),
	)

	filtered_sales = consolidated_sales[
		consolidated_sales["filial_nome"].isin(selected_branches)
		& consolidated_sales["produto_canonico"].isin(selected_products)
	].copy()

	st.dataframe(
		filtered_sales,
		use_container_width=True,
		hide_index=True,
	)

# Tab Resumo dos gerentes
with tab_emails:
	st.subheader("Resumo estruturado dos e-mails dos gerentes")
	sentiment_counts = (
		email_summaries["sentimento_geral"]
		.value_counts()
		.rename_axis("sentimento")
		.reset_index(name="quantidade")
	)
	col1, col2 = st.columns([1, 2])
	with col1:
		st.markdown("**Distribuição de sentimento**")
		st.dataframe(sentiment_counts, use_container_width=True, hide_index=True)
	with col2:
		st.bar_chart(sentiment_counts.set_index("sentimento")[["quantidade"]])

	st.divider()

	for _, row in email_summaries.sort_values("filial_id").iterrows():
		with st.container(border=True):
			st.markdown(f"### {row['filial_nome']} ({row['filial_id']})")
			st.markdown(f"**Sentimento geral:** {row['sentimento_geral']}")
			st.markdown(f"**Resumo:** {row['resumo']}")

			if pd.notna(row.get("destaques")) and str(row["destaques"]).strip():
				st.markdown("**Destaques:**")
				for highlight in str(row["destaques"]).split(" | "):
					st.markdown(f"- {highlight}")

			if pd.notna(row.get("alertas")) and str(row["alertas"]).strip():
				st.markdown("**Alertas:**")
				for alert in str(row["alertas"]).split(" | "):
					st.warning(alert)
			else:
				st.success("Sem alertas relevantes informados pelo gerente.")


# Tab Preços de referência
with tab_prices:
	st.subheader("Preços médios de referência coletados via web")
	st.markdown(
		"""
		Estes preços são extraídos automaticamente da página HTML indicada no desafio técnico.
		Eles são usados para estimar o volume vendido em litros por produto e filial.
		"""
	)
	st.dataframe(
		reference_prices,
		use_container_width=True,
		hide_index=True,
	)

# Tab Arquivos finais
with tab_outputs:
	st.subheader("Arquivos finais gerados")
	st.markdown(
		"""
		Os arquivos abaixo são gerados automaticamente pelo pipeline e podem ser baixados
		para validação ou envio.
		"""
	)

	col1, col2, col3 = st.columns(3)
	with col1:
		st.download_button(
			label="Baixar vendas consolidadas",
			data=convert_df_to_csv_bytes(consolidated_sales),
			file_name=SALES_OUTPUT_FILE,
			mime="text/csv",
			use_container_width=True,
	)
	with col2:
		st.download_button(
			label="Baixar resumo dos gerentes",
			data=convert_df_to_csv_bytes(email_summaries),
			file_name=EMAIL_SUMMARY_OUTPUT_FILE,
			mime="text/csv",
			use_container_width=True,
	)
	with col3:
		st.download_button(
			label="Baixar ranking de faturamento",
			data=convert_df_to_csv_bytes(sales_ranking),
			file_name=SALES_RANKING_OUTPUT_FILE,
			mime="text/csv",
			use_container_width=True,
		)

	st.divider()

	st.markdown("**Prévia: vendas consolidadas**")
	st.dataframe(
		consolidated_sales.head(20),
		use_container_width=True,
		hide_index=True,
	)
	st.markdown("**Prévia: resumo dos gerentes**")
	st.dataframe(
		email_summaries,
		use_container_width=True,
		hide_index=True,
	)