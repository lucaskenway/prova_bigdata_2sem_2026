import argparse
import csv
import json
import os
import sys

from pyspark.sql import SparkSession


def parse_evento(linha: str) -> dict | None:
    linha_limpa = linha.strip()
    if not linha_limpa:
        return None
    return json.loads(linha_limpa)


def main():
    parser = argparse.ArgumentParser(description="Cálculo de receita por usuário via PySpark RDD.")
    parser.add_argument("--input", required=True, help="Caminho do arquivo events.jsonl")
    parser.add_argument("--output", required=True, help="Caminho do arquivo CSV de saída")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Erro: arquivo de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    spark = (
        SparkSession.builder
        .appName("RddPurchaseRevenue")
        .master("local[*]")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    sc = spark.sparkContext
    sc.setLogLevel("ERROR")

    try:
        linhas_rdd = sc.textFile(args.input)

        resultado = (
            linhas_rdd
            .map(parse_evento)
            .filter(lambda ev: ev is not None)
            .filter(
                lambda ev: ev.get("event_type") == "purchase"
                and ev.get("user_id") is not None
                and ev.get("price") is not None
            )
            .map(lambda ev: (int(ev["user_id"]), float(ev["price"])))
            .reduceByKey(lambda a, b: a + b)
            .sortBy(lambda item: item[0])
            .collect()
        )

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8", newline="") as arquivo_saida:
            escritor = csv.writer(arquivo_saida, lineterminator="\n")
            escritor.writerow(["user_id", "revenue"])
            for user_id, revenue in resultado:
                escritor.writerow([user_id, f"{revenue:.2f}"])

    except Exception as erro:
        print(f"Erro durante o processamento RDD: {erro}", file=sys.stderr)
        sys.exit(1)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
