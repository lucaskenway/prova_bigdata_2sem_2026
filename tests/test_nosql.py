import os
from nosql import format_doc, parse


def test_round_trip_amostra():
    raiz_projeto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    caminho = os.path.join(raiz_projeto, "data", "amostra", "products.json")

    with open(caminho, mode="r", encoding="utf-8") as f:
        texto = f.read()

    a = parse(texto)
    b = parse(format_doc(a))

    assert len(a) > 0
    assert a == b

    ordem_esperada = ["product_id", "category", "brand", "price", "title"]
    for doc_a, doc_b in zip(a, b):
        assert list(doc_a.keys())[:5] == ordem_esperada
        assert list(doc_b.keys())[:5] == ordem_esperada
        assert isinstance(doc_a["product_id"], int)
        assert isinstance(doc_a["price"], float)
        assert isinstance(doc_b["product_id"], int)
        assert isinstance(doc_b["price"], float)
