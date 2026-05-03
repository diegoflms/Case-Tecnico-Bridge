# Essa função atende ao requisito da tarefa 3.1. Através das bibliotecas BeautifulSoup e requests, ela faz uma requisição HTTP para a URL fornecida, obtém o conteúdo HTML da página e utiliza o BeautifulSoup para parsear o HTML e extrair os dados da tabela de preços. Os dados extraídos são organizados em um DataFrame do pandas, que é retornado pela função.

from bs4 import BeautifulSoup
import requests
import pandas as pd

PRICES_URL = "https://bridgenoc.github.io/case-postos/precos_marco2025.html"

def scrape_prices(url: str = PRICES_URL) -> pd.DataFrame:
	"""
	Scrape the reference fuel prices table from the provided HTML page.
	"""
	response = requests.get(url, timeout=20)
	response.raise_for_status()
	soup = BeautifulSoup(response.text, 'lxml')

	table = soup.find("table", id="precos")

	headers = []
	for th in table.find("thead").find_all("th"):
		headers.append(th.text.strip())

	rows = []
	for tr in table.find("tbody").find_all("tr"):
		values = []
		for td in tr.find_all("td"):
			values.append(td.text.strip())
		rows.append(values)

	prices = pd.DataFrame(rows, columns=headers)
	prices["preco_medio_litro_brl"] = prices["preco_medio_litro_brl"].astype(float)

	return prices