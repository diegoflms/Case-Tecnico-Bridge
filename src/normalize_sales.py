# Esse arquivo atende ao requisito 3.2 de normalização dos dados. Ele contém a função `normalize_sales_products` que recebe um DataFrame de vendas e retorna um novo DataFrame com uma coluna adicional "produto_canonico" contendo os nomes dos produtos normalizados.

import pandas as pd

PRODUCT_NAME_MAPPING = {
	"Gas. Comum": "Gasolina Comum",
	"Gasolina Comun": "Gasolina Comum",
	"GC": "Gasolina Comum",
	"Gasolina C": "Gasolina Comum",
	"Gasolina Comum": "Gasolina Comum",

	"Etanol Comum": "Etanol",
	"Etanol Hid.": "Etanol",
	"Etanol Hidratado": "Etanol",
	"Etanol": "Etanol",

	"Diesel S-10": "Diesel S10",
	"Diesel S10 Aditivado": "Diesel S10",
	"DSL S10": "Diesel S10",
	"Diesel S10": "Diesel S10",
}

CANONICAL_PRODUCTS = {"Gasolina Comum", "Etanol", "Diesel S10"}

def normalize_product_name(product_name: str) -> str:
	"""
	Normalize a raw product name into the canonical product name.
	"""
	clean_name = str(product_name).strip()

	normalized_name = PRODUCT_NAME_MAPPING.get(clean_name)

	return normalized_name

def normalize_sales_products(sales: pd.DataFrame) -> pd.DataFrame:
	"""
	Normalize product names in a sales DataFrame.
	"""
	normalized_sales = sales.copy()

	normalized_sales["produto_canonico"] = normalized_sales["produto"].apply(normalize_product_name)

	return normalized_sales