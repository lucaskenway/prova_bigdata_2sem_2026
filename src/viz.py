import argparse
import csv
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="Prepara dataset de visualização com participação percentual.")
    parser.add_argument("--input", required=True, help="Caminho do arquivo top_categories.csv")
    parser.add_argument("--output", required=True, help="Caminho do arquivo CSV de saída")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Erro: arquivo de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    try:
        registros = []
        with open(args.input, mode="r", encoding="utf-8", newline="") as arquivo_entrada:
            leitor = csv.DictReader(arquivo_entrada)
            for linha in leitor:
                categoria = linha["category"].strip()
                receita = float(linha["revenue"])
                rank = int(linha["rank"])
                registros.append((categoria, receita, rank))

        # Ordena explicitamente por rank crescente para não depender apenas da ordem do arquivo de entrada
        registros.sort(key=lambda item: item[2])

        total_receita = sum(receita for _, receita, _ in registros)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8", newline="") as arquivo_saida:
            escritor = csv.writer(arquivo_saida, lineterminator="\n")
            escritor.writerow(["category", "revenue", "rank", "pct_share"])
            for categoria, receita, rank in registros:
                pct_share = (receita / total_receita * 100) if total_receita > 0 else 0.0
                escritor.writerow([categoria, f"{receita:.2f}", rank, f"{pct_share:.2f}"])

    except (KeyError, ValueError, OSError) as erro:
        print(f"Erro durante o processamento de visualização: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
