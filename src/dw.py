import argparse
import csv
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="Ranking Top 5 categorias por receita (DW).")
    parser.add_argument("--input", required=True, help="Caminho do arquivo revenue_by_category.csv")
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
                registros.append((categoria, receita))

        registros.sort(key=lambda item: (-item[1], item[0]))
        top_5 = registros[:5]

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8", newline="") as arquivo_saida:
            escritor = csv.writer(arquivo_saida, lineterminator="\n")
            escritor.writerow(["category", "revenue", "rank"])
            for rank, (categoria, receita) in enumerate(top_5, start=1):
                escritor.writerow([categoria, f"{receita:.2f}", rank])

    except (KeyError, ValueError, OSError) as erro:
        print(f"Erro durante o processamento de DW: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
