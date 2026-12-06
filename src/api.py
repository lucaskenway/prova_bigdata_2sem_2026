import argparse
import csv
import json
import os
import sys
from typing import Any

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def carregar_artefatos(input_dir: str) -> dict[str, Any]:
    arquivos_obrigatorios = [
        "revenue_by_category.csv",
        "top_categories.csv",
        "dashboard_dataset.csv",
        "pipeline_summary.json",
    ]
    for nome in arquivos_obrigatorios:
        caminho = os.path.join(input_dir, nome)
        if not os.path.isfile(caminho):
            raise FileNotFoundError(f"Arquivo obrigatório não encontrado: '{caminho}'")

    receita_lista, receita_por_nome = [], {}
    with open(os.path.join(input_dir, "revenue_by_category.csv"), mode="r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            item = {
                "category": row["category"].strip(),
                "revenue": f"{float(row['revenue']):.2f}",
            }
            receita_lista.append(item)
            receita_por_nome[item["category"]] = item

    receita_lista.sort(key=lambda x: x["category"])

    top_categorias = []
    with open(os.path.join(input_dir, "dashboard_dataset.csv"), mode="r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            item = {
                "category": row["category"].strip(),
                "pct_share": f"{float(row['pct_share']):.2f}",
                "rank": int(row["rank"]),
                "revenue": f"{float(row['revenue']):.2f}",
            }
            top_categorias.append(item)

    top_categorias.sort(key=lambda x: x["rank"])

    with open(os.path.join(input_dir, "pipeline_summary.json"), mode="r", encoding="utf-8") as f:
        resumo = json.load(f)

    return {
        "receita_lista": receita_lista,
        "receita_por_nome": receita_por_nome,
        "top_categorias": top_categorias,
        "resumo": resumo,
    }
import argparse
import csv
import json
import os
import sys
from typing import Any

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def carregar_artefatos(input_dir: str) -> dict[str, Any]:
    arquivos_obrigatorios = [
        "revenue_by_category.csv",
        "top_categories.csv",
        "dashboard_dataset.csv",
        "pipeline_summary.json",
    ]
    for nome in arquivos_obrigatorios:
        caminho = os.path.join(input_dir, nome)
        if not os.path.isfile(caminho):
            raise FileNotFoundError(f"Arquivo obrigatório não encontrado: '{caminho}'")

    receita_lista, receita_por_nome = [], {}
    with open(os.path.join(input_dir, "revenue_by_category.csv"), mode="r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            item = {
                "category": row["category"].strip(),
                "revenue": f"{float(row['revenue']):.2f}",
            }
            receita_lista.append(item)
            receita_por_nome[item["category"]] = item

    receita_lista.sort(key=lambda x: x["category"])

    top_categorias = []
    with open(os.path.join(input_dir, "dashboard_dataset.csv"), mode="r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            item = {
                "category": row["category"].strip(),
                "pct_share": f"{float(row['pct_share']):.2f}",
                "rank": int(row["rank"]),
                "revenue": f"{float(row['revenue']):.2f}",
            }
            top_categorias.append(item)

    top_categorias.sort(key=lambda x: x["rank"])

    with open(os.path.join(input_dir, "pipeline_summary.json"), mode="r", encoding="utf-8") as f:
        resumo = json.load(f)

    return {
        "receita_lista": receita_lista,
        "receita_por_nome": receita_por_nome,
        "top_categorias": top_categorias,
        "resumo": resumo,
    }


def criar_app(dados: dict[str, Any]) -> FastAPI:
    app = FastAPI(title="API Pipeline Big Data", docs_url=None, redoc_url=None, openapi_url=None)

    @app.exception_handler(StarletteHTTPException)
    async def tratar_erro_http(request: Request, exc: StarletteHTTPException):
        if exc.status_code == 404:
            mensagem = f"Rota não encontrada: {request.url.path}"
        elif exc.status_code == 405:
            mensagem = f"Método {request.method} não permitido para {request.url.path}"
        else:
            mensagem = str(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={"erro": mensagem},
            headers=exc.headers,
        )

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/receita-por-categoria")
    def obter_receitas():
        return dados["receita_lista"]

    @app.get("/receita-por-categoria/{categoria}")
    def obter_receita_categoria(categoria: str):
        item = dados["receita_por_nome"].get(categoria)
        if item is None:
            return JSONResponse(
                status_code=404,
                content={"erro": f"Categoria '{categoria}' não encontrada."},
            )
        return item

    @app.get("/top-categorias")
    def obter_top_categorias():
        return dados["top_categorias"]

    @app.get("/resumo")
    def obter_resumo():
        return dados["resumo"]

    return app


def main():
    parser = argparse.ArgumentParser(description="API HTTP para consulta dos artefatos do pipeline.")
    parser.add_argument("--input", required=True, help="Diretório contendo os arquivos já gerados")
    parser.add_argument("--port", type=int, default=8000, help="Porta HTTP do servidor (padrão: 8000)")
    args = parser.parse_args()

    if not os.path.isdir(args.input):
        print(f"Erro: diretório de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    try:
        dados = carregar_artefatos(args.input)
        app = criar_app(dados)
        uvicorn.run(app, host="0.0.0.0", port=args.port, log_level="warning")
    except Exception as erro:
        print(f"Erro ao iniciar a API: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
