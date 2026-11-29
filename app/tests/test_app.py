"""Testes de integração: precisam de um PostgreSQL acessível em AIVEN_DB_URL.
No GitHub Actions, o workflow sobe um PostgreSQL de teste automaticamente.

Cobrem os 5 campos do tema (título, autor, ano de publicação, exemplares e
situação) no banco, no formulário, na listagem e na API, além do /healthz."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

pytestmark = pytest.mark.skipif(
    not os.environ.get("AIVEN_DB_URL"), reason="AIVEN_DB_URL não definida"
)

LIVRO = {
    "titulo": "Capitães da Areia",
    "autor": "Jorge Amado",
    "ano_publicacao": "1937",
    "exemplares": "3",
    "situacao": "disponivel",
}


@pytest.fixture()
def client():
    import app as app_module
    import db

    db.ensure_schema()
    with db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE livros RESTART IDENTITY;")
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def test_healthz_ok(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_crud_completo(client):
    # criar
    resp = client.post("/livros", data=LIVRO)
    assert resp.status_code == 302

    # listar (API e página)
    dados = client.get("/api/livros").get_json()
    assert len(dados) == 1
    livro = dados[0]
    assert livro["titulo"] == "Capitães da Areia"
    assert livro["autor"] == "Jorge Amado"
    assert livro["ano_publicacao"] == 1937
    assert livro["exemplares"] == 3
    assert livro["situacao"] == "disponivel"
    pagina = client.get("/").get_data(as_text=True)
    assert "Capitães da Areia" in pagina
    assert "Jorge Amado · 1937" in pagina
    assert "3 exemplar(es)" in pagina
    assert "Disponível" in pagina
    livro_id = livro["id"]
    assert client.get(f"/livros/{livro_id}/editar").status_code == 200

    # editar
    alterado = {**LIVRO, "exemplares": "5", "situacao": "emprestado"}
    resp = client.post(f"/livros/{livro_id}", data=alterado)
    assert resp.status_code == 302
    livro = client.get("/api/livros").get_json()[0]
    assert livro["exemplares"] == 5
    assert livro["situacao"] == "emprestado"

    # excluir
    resp = client.post(f"/livros/{livro_id}/excluir")
    assert resp.status_code == 302
    assert client.get("/api/livros").get_json() == []


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("titulo", "   "),
        ("autor", ""),
        ("ano_publicacao", "abc"),
        ("ano_publicacao", "1200"),
        ("ano_publicacao", "3000"),
        ("exemplares", "0"),
        ("exemplares", "1000"),
        ("exemplares", "2.5"),
        ("situacao", "perdido"),
    ],
)
def test_validacao_dos_campos(client, campo, valor):
    resp = client.post("/livros", data={**LIVRO, campo: valor})
    assert resp.status_code == 400
    assert client.get("/api/livros").get_json() == []


def test_livro_inexistente(client):
    assert client.get("/livros/9999/editar").status_code == 404
    assert client.post("/livros/9999", data=LIVRO).status_code == 404
    assert client.post("/livros/9999/excluir").status_code == 404


def test_healthz_sem_banco(client, monkeypatch):
    monkeypatch.setenv("AIVEN_DB_URL", "postgres://x:y@127.0.0.1:1/nada")
    resp = client.get("/healthz")
    assert resp.status_code == 503
