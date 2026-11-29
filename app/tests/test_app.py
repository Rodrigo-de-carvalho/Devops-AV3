"""Testes de integração: precisam de um PostgreSQL acessível em AIVEN_DB_URL.
No GitHub Actions, o workflow sobe um PostgreSQL de teste automaticamente.

Cobrem os 5 campos do tema (solicitante, atividade, valor, data do pedido e
situação) no banco, no formulário, na listagem e na API, além do /healthz."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

pytestmark = pytest.mark.skipif(
    not os.environ.get("AIVEN_DB_URL"), reason="AIVEN_DB_URL não definida"
)

PEDIDO = {
    "solicitante": "Maria das Graças",
    "atividade": "Venda de acarajé",
    "valor": "1500,50",
    "data_pedido": "2026-11-20",
    "status": "em_analise",
}


@pytest.fixture()
def client():
    import app as app_module
    import db

    db.ensure_schema()
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE solicitacoes RESTART IDENTITY;")
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def test_healthz_ok(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_crud_completo(client):
    # criar
    resp = client.post("/solicitacoes", data=PEDIDO)
    assert resp.status_code == 302

    # listar (API e página)
    dados = client.get("/api/solicitacoes").get_json()
    assert len(dados) == 1
    pedido = dados[0]
    assert pedido["solicitante"] == "Maria das Graças"
    assert pedido["atividade"] == "Venda de acarajé"
    assert pedido["valor"] == "1500.50"
    assert pedido["data_pedido"] == "2026-11-20"
    assert pedido["status"] == "em_analise"
    pagina = client.get("/").get_data(as_text=True)
    assert "Maria das Graças" in pagina
    assert "R$ 1.500,50" in pagina
    assert "20/11/2026" in pagina
    assert "Em análise" in pagina
    item_id = pedido["id"]
    assert client.get(f"/solicitacoes/{item_id}/editar").status_code == 200

    # editar
    alterado = {**PEDIDO, "valor": "2000", "status": "aprovado", "data_pedido": "2026-11-25"}
    resp = client.post(f"/solicitacoes/{item_id}", data=alterado)
    assert resp.status_code == 302
    pedido = client.get("/api/solicitacoes").get_json()[0]
    assert pedido["valor"] == "2000.00"
    assert pedido["status"] == "aprovado"
    assert pedido["data_pedido"] == "2026-11-25"

    # excluir
    resp = client.post(f"/solicitacoes/{item_id}/excluir")
    assert resp.status_code == 302
    assert client.get("/api/solicitacoes").get_json() == []


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("solicitante", "   "),
        ("atividade", ""),
        ("valor", "abc"),
        ("valor", "0"),
        ("valor", "-10"),
        ("valor", "200000"),
        ("data_pedido", "31/02/2026"),
        ("status", "inventado"),
    ],
)
def test_validacao_dos_campos(client, campo, valor):
    resp = client.post("/solicitacoes", data={**PEDIDO, campo: valor})
    assert resp.status_code == 400
    assert client.get("/api/solicitacoes").get_json() == []


def test_pedido_inexistente(client):
    assert client.get("/solicitacoes/9999/editar").status_code == 404
    assert client.post("/solicitacoes/9999", data=PEDIDO).status_code == 404
    assert client.post("/solicitacoes/9999/excluir").status_code == 404


def test_healthz_sem_banco(client, monkeypatch):
    monkeypatch.setenv("AIVEN_DB_URL", "postgres://x:y@127.0.0.1:1/nada")
    resp = client.get("/healthz")
    assert resp.status_code == 503
