import argparse
import csv
import os
import sys
from collections import defaultdict


def processar_mapreduce(conteudo: str) -> list[tuple[str, int]]:
    # 1. MAP: normaliza para minúsculas, divide por espaços em branco e emite (palavra, 1)
    pares_mapeados = []
    for palavra in conteudo.split():
        pares_mapeados.append((palavra, 1))

    # 2. SHUFFLE: agrupa todas as ocorrências por chave (palavra)
    agrupado = defaultdict(list)
    for palavra, contagem in pares_mapeados:
        agrupado[palavra].append(contagem)

    # 3. REDUCE: soma os valores de cada chave
    reduzido = []
    for palavra, contagens in agrupado.items():
        reduzido.append((palavra, sum(contagens)))

    # Ordena por count decrescente (-item[1]) e, em empate, word crescente (item[0])
    return sorted(reduzido, key=lambda item: (-item[1], item[0]))


def main():
    parser = argparse.ArgumentParser(description="Contagem de palavras via MapReduce.")
    parser.add_argument("--input", required=True, help="Caminho do arquivo de entrada")
    parser.add_argument("--output", required=True, help="Caminho do arquivo CSV de saída")
    args = parser.parse_args()

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    try:
        with open(args.input, mode="r", encoding="utf-8") as arquivo_entrada:
            conteudo = arquivo_entrada.read()

        resultado = processar_mapreduce(conteudo)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8", newline="") as arquivo_saida:
            escritor = csv.writer(arquivo_saida, lineterminator="\n")
            escritor.writerow(["word", "count"])
            escritor.writerows(resultado)

    except FileNotFoundError:
        print(f"Erro: arquivo de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)
    except OSError as erro:
        print(f"Erro de entrada/saída: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
