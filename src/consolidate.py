from pathlib import Path
import pandas as pd

from src.load_data import load_sales_csv, load_email_text
from src.normalize_sales import normalize_sales_products
from src.scrape_prices import scrape_prices
from src.summarize_emails import summarize_manager_email
from src.utils import extract_branch_id_from_filename, extract_branch_name_from_email

SALES_OUTPUT_FILE = "vendas_consolidadas_marco2025.csv"
EMAIL_SUMMARY_OUTPUT_FILE = "resumo_gerentes_marco2025.csv"
SALES_RANKING_OUTPUT_FILE = "ranking_faturamento_marco2025.csv"

def consolidate_sales(sales_folder: str | Path, emails_folder: str | Path) -> pd.DataFrame:
	"""
	Load, normalize and consolidate all sales files.
	"""
	sales_folder = Path(sales_folder)
	emails_folder = Path(emails_folder)

	reference_prices = scrape_prices()

	consolidated_sales = []

	for sales_file in sorted(sales_folder.glob("*.csv")):
		branch_id = extract_branch_id_from_filename(sales_file)

		email_file = emails_folder / f"email_{branch_id}_marco2025.txt"
		email_text = load_email_text(email_file)
		branch_name = extract_branch_name_from_email(email_text)

		sales = load_sales_csv(sales_file)
		sales = normalize_sales_products(sales)

		sales["filial_id"] = branch_id
		sales["filial_nome"] = branch_name

		sales = sales.merge(reference_prices, left_on="produto_canonico", right_on="produto", how="left")

		sales["volume_estimado_litros"] = (sales["valor_total_brl"] / sales["preco_medio_litro_brl"])

		final_columns = [
			"data",
			"filial_id",
			"filial_nome",
			"produto_canonico",
			"valor_total_brl",
			"preco_medio_litro_brl",
			"volume_estimado_litros",
		]
		consolidated_sales.append(sales[final_columns])

	return pd.concat(consolidated_sales, ignore_index=True)

def consolidate_email_summaries(emails_folder: str | Path) -> pd.DataFrame:
	"""
	Load all manager emails and summarize them using the AI API.
	"""
	emails_folder = Path(emails_folder)

	email_summaries = []

	for email_file in sorted(emails_folder.glob("*.txt")):
		branch_id = extract_branch_id_from_filename(email_file)
		email_text = load_email_text(email_file)
		branch_name = extract_branch_name_from_email(email_text)

		summary = summarize_manager_email(email_text)

		email_summaries.append(
			{
				"filial_id": branch_id,
				"filial_nome": branch_name,
				"resumo": summary["resumo"],
				"destaques": " | ".join(summary["destaques"]),
				"alertas": " | ".join(summary["alertas"]),
				"sentimento_geral": summary["sentimento_geral"],
			}
		)

	return pd.DataFrame(email_summaries)

def build_sales_ranking(consolidated_sales: pd.DataFrame) -> pd.DataFrame:
	"""
	Build a revenue ranking by branch and product.
	"""
	ranking = (
		consolidated_sales
		.groupby(
			["filial_id", "filial_nome", "produto_canonico"],
			as_index=False,
		)
		.agg(
			valor_total_brl=("valor_total_brl", "sum"),
			volume_estimado_litros=("volume_estimado_litros", "sum"),
		)
		.sort_values("valor_total_brl", ascending=False)
	)

	return ranking

def run_pipeline(sales_folder: str | Path = "data/input/sales", emails_folder: str | Path = "data/input/emails", output_folder: str | Path = "data/output") -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
	"""
	Run the full case pipeline and export all output files.
	"""
	output_folder = Path(output_folder)

	consolidated_sales = consolidate_sales(sales_folder=sales_folder, emails_folder=emails_folder)

	email_summaries = consolidate_email_summaries(emails_folder=emails_folder)

	sales_ranking = build_sales_ranking(consolidated_sales)

	consolidated_sales.to_csv(output_folder / SALES_OUTPUT_FILE, index=False)

	email_summaries.to_csv(output_folder / EMAIL_SUMMARY_OUTPUT_FILE, index=False)

	sales_ranking.to_csv(output_folder / SALES_RANKING_OUTPUT_FILE, index=False)

	return consolidated_sales, email_summaries, sales_ranking