# Exibir os resultados consolidados

from src.consolidate import run_pipeline

if __name__ == "__main__":
	sales, summaries, ranking = run_pipeline()

	print("\nConsolidated sales:")
	print(sales.head())

	print("\nManager email summaries:")
	print(summaries.head())

	print("\nSales ranking:")
	print(ranking.head())