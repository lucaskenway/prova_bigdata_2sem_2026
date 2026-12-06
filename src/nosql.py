import argparse
import json
import os
import sys
from collections import defaultdict
from typing import Any

ORDEM_CAMPOS = ("product_id", "category", "brand", "price", "title")


def _normalizar_documento(doc: dict[str, Any]) -> dict[str, Any]:
    normalizado: dict[str, Any] = {}
    for campo in ORDEM_CAMPOS:
        if campo not in doc:
            raise ValueError(f"Campo obrigatório ausente no documento: '{campo}'")
        valor = doc[campo]
        if campo == "product_id" and valor is not None:
            valor = int(valor)
        elif campo == "price" and valor is not None:
            valor = float(valor)
        normalizado[campo] = valor

    for chave, valor in doc.items():
        if chave not in normalizado:
            normalizado[chave] = valor

    return normalizado


def parse(raw_text: str) -> list[dict[str, Any]]:
    texto = raw_text.strip()
    if not texto:
        return []

    if texto.startswith("["):
        dados = json.loads(texto)
        if not isinstance(dados, list) or not all(isinstance(item, dict) for item in dados):
            raise ValueError("Entrada JSON deve conter uma lista de objetos/documentos.")
        return [_normalizar_documento(item) for item in dados]

    documentos = []
    for numero_linha, linha in enumerate(texto.splitlines(), start=1):
        linha_limpa = linha.strip()
        if not linha_limpa:
            continue
        doc = json.loads(linha_limpa)
        if not isinstance(doc, dict):
            raise ValueError(f"Linha {numero_linha} não é um documento JSON válido.")
        documentos.append(_normalizar_documento(doc))
    return documentos


def format_doc(documentos: list[dict[str, Any]]) -> str:
    if not documentos:
        return ""
    linhas = []
    for doc in documentos:
        ordenado = _normalizar_documento(doc)
        linhas.append(json.dumps(ordenado, ensure_ascii=False))
    return "\n".join(linhas)


class DocumentCollection:
    def __init__(self, documentos: list[dict[str, Any]] | None = None):
        self._documentos: list[dict[str, Any]] = list(documentos) if documentos else []

    def aggregate(self, pipeline: list[dict[str, Any]]) -> list[dict[str, Any]]:
        resultados = list(self._documentos)

        for estagio in pipeline:
            if "$match" in estagio:
                condicoes = estagio["$match"]
                resultados = [
                    doc for doc in resultados
                    if all(
                        campo in doc and doc[campo] is not None
                        for campo, regra in condicoes.items()
                        if regra == {"$exists": True, "$ne": None}
                    )
                ]

            elif "$group" in estagio:
                spec = estagio["$group"]
                campo_chave = spec["_id"].lstrip("$")
                contagens: dict[Any, int] = defaultdict(int)
                for doc in resultados:
                    contagens[doc.get(campo_chave)] += 1
                resultados = [
                    {"_id": chave, "count": total}
                    for chave, total in contagens.items()
                ]

            elif "$sort" in estagio:
                criterios = list(estagio["$sort"].items())
                for campo, direcao in reversed(criterios):
                    resultados = sorted(
                        resultados,
                        key=lambda item, c=campo: item[c],
                        reverse=(direcao == -1),
                    )

            else:
                raise ValueError(f"Estágio de agregação não suportado: {list(estagio.keys())}")

        return resultados


def main():
    parser = argparse.ArgumentParser(description="Consulta agregada em coleção NoSQL de documentos.")
    parser.add_argument("--input", required=True, help="Caminho do arquivo de documentos (.jsonl ou .json)")
    parser.add_argument("--output", required=True, help="Caminho do arquivo JSON de saída (catalog_query.json)")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"Erro: arquivo de entrada '{args.input}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    output_path = os.path.abspath(args.output)
    output_dir = os.path.dirname(output_path)

    try:
        with open(args.input, mode="r", encoding="utf-8") as arquivo_entrada:
            conteudo = arquivo_entrada.read()

        documentos = parse(conteudo)
        colecao = DocumentCollection(documentos)

        pipeline = [
            {"$match": {"category": {"$exists": True, "$ne": None}}},
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"_id": 1}},
        ]
        agregado = colecao.aggregate(pipeline)

        saida_json = {registro["_id"]: registro["count"] for registro in agregado}

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(output_path, mode="w", encoding="utf-8") as arquivo_saida:
            json.dump(saida_json, arquivo_saida, ensure_ascii=False, indent=2, sort_keys=True)
            arquivo_saida.write("\n")

    except (json.JSONDecodeError, ValueError, TypeError, OSError) as erro:
        print(f"Erro ao processar documentos NoSQL: {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
