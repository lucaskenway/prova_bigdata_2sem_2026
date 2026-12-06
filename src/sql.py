import argparse
import csv
import os
import sys

from pyspark.sql import SparkSession


def main():
    parser = argparse.ArgumentParser(description="Cálculo de receita por categoria via Spark SQL.")
    parser.add_argument("--input", required=True, help="Diretório contendo events.parquet e products.parquet")
    parser.add_argument("--output", required=True, help="Caminho do arquivo CSV de saída")
    args = parser.parse_args()

    if not os.path.isdir(args.input):
        print(f"Erro: diretório de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    events_path = os.path.join(args.input, "events.parquet")
    products_path = os.path.join(args.input, "products.parquet")
    if not os.path.exists(events_path) or not os.path.exists(products_path):
        print(
            f"Erro: '{args.input}' deve conter 'events.parquet' e 'products.parquet'.",
            file=sys.stderr,
        )
        sys.exit(1)

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    spark = (
        SparkSession.builder
        .appName("SqlCategoryRevenue")
        .master("local[*]")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    try:
        events_df = spark.read.parquet(events_path)
        products_df = spark.read.parquet(products_path)

        events_df.createOrReplaceTempView("events")
        products_df.createOrReplaceTempView("products")

        query = """
            SELECT
                p.category AS category,
                SUM(e.price) AS revenue
            FROM events e
            INNER JOIN products p
                ON e.product_id = p.product_id
            WHERE e.event_type = 'purchase'
              AND e.price IS NOT NULL
              AND p.category IS NOT NULL
            GROUP BY p.category
            ORDER BY category ASC
        """
        resultado = spark.sql(query).collect()

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8", newline="") as arquivo_saida:
            escritor = csv.writer(arquivo_saida, lineterminator="\n")
            escritor.writerow(["category", "revenue"])
            for row in resultado:
                escritor.writerow([row["category"], f"{float(row['revenue']):.2f}"])

    except Exception as erro:
        print(f"Erro durante o processamento Spark SQL: {erro}", file=sys.stderr)
        sys.exit(1)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
