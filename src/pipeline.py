import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile


def executar_estagio(run_sh: str, estagio: str, input_path: str, output_path: str) -> None:
    comando = [run_sh, estagio, "--input", input_path, "--output", output_path]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    if resultado.returncode != 0:
        detalhe = resultado.stderr.strip() or resultado.stdout.strip()
        raise RuntimeError(f"Estágio '{estagio}' falhou (código {resultado.returncode}): {detalhe}")


def main():
    parser = argparse.ArgumentParser(description="Pipeline integrado ponta a ponta.")
    parser.add_argument("--input", required=True, help="Diretório contendo os arquivos de entrada")
    parser.add_argument("--output", required=True, help="Caminho do arquivo JSON de resumo de saída")
    args = parser.parse_args()

    if not os.path.isdir(args.input):
        print(f"Erro: diretório de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    input_dir = os.path.abspath(args.input)
    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    run_sh = os.path.join(project_root, "run.sh")

    temp_dir = tempfile.mkdtemp(prefix="pipeline_bd_")

    try:
        stream_out = os.path.join(temp_dir, "event_counts.csv")
        nosql_out = os.path.join(temp_dir, "catalog_query.json")
        rdd_out = os.path.join(temp_dir, "revenue_by_user.csv")
        sql_out = os.path.join(temp_dir, "revenue_by_category.csv")
        ml_out = os.path.join(temp_dir, "ml_metrics.json")
        nlp_out = os.path.join(temp_dir, "sentiments.csv")
        dw_out = os.path.join(temp_dir, "top_categories.csv")

        executar_estagio(run_sh, "stream", os.path.join(input_dir, "events.jsonl"), stream_out)
        executar_estagio(run_sh, "nosql", os.path.join(input_dir, "products.json"), nosql_out)
        executar_estagio(run_sh, "rdd", os.path.join(input_dir, "events.jsonl"), rdd_out)
        executar_estagio(run_sh, "sql", input_dir, sql_out)
        executar_estagio(run_sh, "ml", os.path.join(input_dir, "features.parquet"), ml_out)
        executar_estagio(run_sh, "nlp", os.path.join(input_dir, "reviews.jsonl"), nlp_out)
        executar_estagio(run_sh, "dw", sql_out, dw_out)

        event_counts = {}
        with open(stream_out, mode="r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                event_counts[row["event_type"]] = int(row["count"])

        with open(nosql_out, mode="r", encoding="utf-8") as f:
            products_por_categoria = json.load(f)

        usuarios_com_receita = 0
        with open(rdd_out, mode="r", encoding="utf-8", newline="") as f:
            for _ in csv.DictReader(f):
                usuarios_com_receita += 1

        linhas_dw = []
        with open(dw_out, mode="r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                linhas_dw.append((int(row["rank"]), row["category"].strip()))

        linhas_dw.sort(key=lambda item: item[0])
        categorias_ranqueadas = [categoria for _, categoria in linhas_dw]
        top_category = categorias_ranqueadas[0] if categorias_ranqueadas else None

        with open(ml_out, mode="r", encoding="utf-8") as f:
            ml_data = json.load(f)
            ml_accuracy = float(ml_data["accuracy"])

        sentiment_counts = {"pos": 0, "neg": 0, "neu": 0}
        with open(nlp_out, mode="r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                sentimento = row["sentiment"]
                if sentimento in sentiment_counts:
                    sentiment_counts[sentimento] += 1

        resumo = {
            "event_counts": event_counts,
            "products_por_categoria": products_por_categoria,
            "usuarios_com_receita": usuarios_com_receita,
            "categorias_ranqueadas": categorias_ranqueadas,
            "top_category": top_category,
            "ml_accuracy": ml_accuracy,
            "sentiment_counts": sentiment_counts,
        }

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8") as f:
            json.dump(resumo, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")

    except Exception as erro:
        print(f"Erro durante a execução do pipeline: {erro}", file=sys.stderr)
        sys.exit(1)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
