import argparse
import json
import os
import sys

import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

FEATURES = ["price", "price_ratio", "user_bucket"]
TARGET = "converteu"


def main():
    parser = argparse.ArgumentParser(description="Treinamento e avaliação de modelo de ML.")
    parser.add_argument("--input", required=True, help="Caminho do arquivo Parquet de entrada")
    parser.add_argument("--output", required=True, help="Caminho do arquivo JSON de saída")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Erro: entrada '{args.input}' não encontrada.", file=sys.stderr)
        sys.exit(1)

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    try:
        df = pd.read_parquet(args.input)

        X = df[FEATURES].to_numpy()
        y = df[TARGET].to_numpy()

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.3, random_state=42, shuffle=True
        )

        modelo = DecisionTreeClassifier(random_state=42)
        modelo.fit(X_train, y_train)

        acc = accuracy_score(y_test, modelo.predict(X_test))

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8") as arquivo_saida:
            json.dump({"accuracy": round(float(acc), 4)}, arquivo_saida, indent=2)
            arquivo_saida.write("\n")

    except Exception as erro:
        print(f"Erro durante o processamento de ML: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
