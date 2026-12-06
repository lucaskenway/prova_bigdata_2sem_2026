from concurrent.futures import ThreadPoolExecutor
import json
import pytest
from fastapi.testclient import TestClient
from api import carregar_artefatos, criar_app


@pytest.fixture
def cliente(tmp_path):
    (tmp_path / "revenue_by_category.csv").write_text(
        "category,revenue\n"
        "b,50.00\n"
        "a,150.00\n",
        encoding="utf-8",
    )
    (tmp_path / "top_categories.csv").write_text(
        "category,revenue,rank\n"
        "a,150.00,1\n"
        "b,50.00,2\n",
        encoding="utf-8",
    )
    (tmp_path / "dashboard_dataset.csv").write_text(
        "category,revenue,rank,pct_share\n"
        "a,150.00,1,75.00\n"
        "b,50.00,2,25.00\n",
        encoding="utf-8",
    )
    resumo = {
        "categorias_ranqueadas": ["a", "b"],
        "event_counts": {"purchase": 2},
        "ml_accuracy": 0.90,
        "products_por_categoria": {"a": 2, "b": 1},
        "sentiment_counts": {"neg": 0, "neu": 1, "pos": 1},
        "top_category": "a",
        "usuarios_com_receita": 2,
    }
    (tmp_path / "pipeline_summary.json").write_text(
        json.dumps(resumo, sort_keys=True),
        encoding="utf-8",
    )

    dados = carregar_artefatos(str(tmp_path))
    app = criar_app(dados)
    return TestClient(app)


def test_health(cliente):
    resp = cliente.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_receita_por_categoria_ordenada(cliente):
    resp = cliente.get("/receita-por-categoria")
    assert resp.status_code == 200
    assert resp.json() == [
        {"category": "a", "revenue": "150.00"},
        {"category": "b", "revenue": "50.00"},
    ]


def test_receita_categoria_existente(cliente):
    resp = cliente.get("/receita-por-categoria/a")
    assert resp.status_code == 200
    assert resp.json() == {"category": "a", "revenue": "150.00"}


def test_receita_categoria_inexistente_404(cliente):
    resp = cliente.get("/receita-por-categoria/nao-existe")
    assert resp.status_code == 404
    assert "erro" in resp.json()


def test_top_categorias_chaves_ordenadas(cliente):
    resp = cliente.get("/top-categorias")
    assert resp.status_code == 200
    dados = resp.json()
    assert dados == [
        {"category": "a", "pct_share": "75.00", "rank": 1, "revenue": "150.00"},
        {"category": "b", "pct_share": "25.00", "rank": 2, "revenue": "50.00"},
    ]
    assert list(dados[0].keys()) == ["category", "pct_share", "rank", "revenue"]


def test_resumo_chaves_ordenadas(cliente):
    resp = cliente.get("/resumo")
    assert resp.status_code == 200
    body = resp.json()
    assert body["top_category"] == "a"
    assert list(body.keys()) == sorted(body.keys())


def test_caminho_inexistente_404(cliente):
    resp = cliente.get("/rota-desconhecida")
    assert resp.status_code == 404
    assert "erro" in resp.json()


def test_metodo_nao_permitido_405(cliente):
    resp = cliente.post("/health")
    assert resp.status_code == 405
    assert "erro" in resp.json()


def test_requisicoes_concorrentes(cliente):
    rotas = ["/health", "/top-categorias", "/receita-por-categoria", "/resumo"] * 3
    with ThreadPoolExecutor(max_workers=4) as pool:
        respostas = list(pool.map(cliente.get, rotas))
    assert all(r.status_code == 200 for r in respostas)


def test_carregar_artefatos_arquivo_faltando(tmp_path):
    (tmp_path / "revenue_by_category.csv").write_text("category,revenue\n", encoding="utf-8")
    with pytest.raises(FileNotFoundError):
        carregar_artefatos(str(tmp_path))
