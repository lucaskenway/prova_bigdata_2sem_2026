import argparse
import csv
import json
import os
import string
import sys

LEXICO_POSITIVO = {
    "excelente",
    "adorei",
    "recomendo",
    "otima",
    "rapida",
    "satisfeito",
    "perfeito",
    "funcionou",
    "bem",
    "gostei",
    "muito",
    "bastante",
    "super",
    "qualidade",
}

LEXICO_NEGATIVO = {
    "pessimo",
    "quebrou",
    "nao",
    "ruim",
    "defeito",
    "horrivel",
    "decepcionado",
    "fraco",
    "perda",
}


def classificar_sentimento(texto: str) -> tuple[int, str]:
    tokens_brutos = texto.split()
    total_tokens = len(tokens_brutos)

    pos_count = 0
    neg_count = 0
    for token in tokens_brutos:
        limpo = token.lower().strip(string.punctuation)
        if not limpo:
            continue
        if limpo in LEXICO_POSITIVO:
            pos_count += 1
        elif limpo in LEXICO_NEGATIVO:
            neg_count += 1

    if pos_count > neg_count:
        sentimento = "pos"
    elif neg_count > pos_count:
        sentimento = "neg"
    else:
        sentimento = "neu"

    return total_tokens, sentimento


def main():
    parser = argparse.ArgumentParser(description="Análise léxica de sentimento em reviews.")
    parser.add_argument("--input", required=True, help="Caminho do arquivo reviews.jsonl")
    parser.add_argument("--output", required=True, help="Caminho do arquivo CSV de saída")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Erro: arquivo de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    try:
        registros = []
        with open(args.input, mode="r", encoding="utf-8") as arquivo_entrada:
            for linha in arquivo_entrada:
                linha_limpa = linha.strip()
                if not linha_limpa:
                    continue
                doc = json.loads(linha_limpa)
                review_id = str(doc["review_id"])
                texto = str(doc.get("text", ""))
                total_tokens, sentiment = classificar_sentimento(texto)
                registros.append((review_id, total_tokens, sentiment))

        registros.sort(key=lambda item: item[0])

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8", newline="") as arquivo_saida:
            escritor = csv.writer(arquivo_saida, lineterminator="\n")
            escritor.writerow(["review_id", "tokens", "sentiment"])
            escritor.writerows(registros)

    except (json.JSONDecodeError, KeyError, ValueError, OSError) as erro:
        print(f"Erro ao processar reviews: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
