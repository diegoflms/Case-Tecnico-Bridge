# Este módulo contém funções para carregar os dados de vendas e textos dos emails a partir dos arquivos CSV e TXT fornecidos. São funções diretas e simples, para auxiliar o processo de obtenção dos dados.
# A biblioteca pathlib auxilia para verificar se o arquivo existe, ler e conteúdo dos arquivos. O pandas atua como a estrutura de dados principal para armazenar os dados de vendas em DataFrames.

from pathlib import Path
import pandas as pd

def load_sales_csv(file_path: str | Path) -> pd.DataFrame:
	"""
	Load a sales CSV file into a DataFrame.
	"""
	file_path = Path(file_path)

	if not file_path.exists():
		raise FileNotFoundError(f"Sales file not found: {file_path}")

	sales = pd.read_csv(file_path)

	return sales

def load_email_text(file_path: str | Path) -> str:
	"""
	Load a manager email text file.
	"""
	file_path = Path(file_path)

	if not file_path.exists():
		raise FileNotFoundError(f"Email file not found: {file_path}")

	email_text = file_path.read_text(encoding="utf-8").strip()

	return email_text