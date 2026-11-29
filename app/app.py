"""
Biblioteca Comunitária — CRUD do Projeto 0 (DevOps, AV3).

Cadastro do acervo de uma biblioteca comunitária, guardado no PostgreSQL
gerenciado da Aiven. Campos do tema: título, autor, ano de publicação
(número), quantidade de exemplares (número) e situação do livro.
Mantém as quatro operações de CRUD e o /healthz do modelo.
"""

import logging
from datetime import date

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.logger.setLevel(logging.INFO)

ANO_MINIMO = 1450  # prensa de Gutenberg
EXEMPLARES_MAXIMO = 999


@app.before_request
def preparar_banco():
    # O health check testa o banco por conta própria e não pode falhar aqui.
    if request.path != "/healthz":
        db.ensure_schema()


def ler_inteiro(nome, mensagem):
    try:
        return int(request.form.get(nome, "").strip())
    except ValueError:
        abort(400, mensagem)


def ler_formulario():
    """Valida os campos enviados pelo formulário. Responde 400 se algo estiver errado."""
    titulo = request.form.get("titulo", "").strip()
    autor = request.form.get("autor", "").strip()
    ano = ler_inteiro("ano_publicacao", "Ano de publicação inválido.")
    exemplares = ler_inteiro("exemplares", "Quantidade de exemplares inválida.")
    situacao = request.form.get("situacao", "disponivel").strip()

    if not titulo:
        abort(400, "O título é obrigatório.")
    if not autor:
        abort(400, "O autor é obrigatório.")
    if not ANO_MINIMO <= ano <= date.today().year:
        abort(400, f"O ano deve estar entre {ANO_MINIMO} e o ano atual.")
    if not 1 <= exemplares <= EXEMPLARES_MAXIMO:
        abort(400, f"A quantidade de exemplares deve ficar entre 1 e {EXEMPLARES_MAXIMO}.")
    if situacao not in db.SITUACOES:
        abort(400, "Situação inválida.")

    return {
        "titulo": titulo[:150],
        "autor": autor[:120],
        "ano_publicacao": ano,
        "exemplares": exemplares,
        "situacao": situacao,
    }


@app.route("/")
def index():
    return render_template(
        "index.html",
        livros=db.listar(),
        situacoes=db.SITUACOES,
        ano_atual=date.today().year,
    )


@app.route("/livros", methods=["POST"])
def criar():
    db.criar(ler_formulario())
    return redirect(url_for("index"))


@app.route("/livros/<int:livro_id>/editar")
def editar(livro_id):
    livro = db.buscar(livro_id)
    if livro is None:
        abort(404)
    return render_template(
        "editar.html", livro=livro, situacoes=db.SITUACOES, ano_atual=date.today().year
    )


@app.route("/livros/<int:livro_id>", methods=["POST"])
def atualizar(livro_id):
    if not db.atualizar(livro_id, ler_formulario()):
        abort(404)
    return redirect(url_for("index"))


@app.route("/livros/<int:livro_id>/excluir", methods=["POST"])
def excluir(livro_id):
    if not db.excluir(livro_id):
        abort(404)
    return redirect(url_for("index"))


@app.route("/api/livros")
def api_livros():
    return jsonify(
        [
            {
                "id": livro["id"],
                "titulo": livro["titulo"],
                "autor": livro["autor"],
                "ano_publicacao": livro["ano_publicacao"],
                "exemplares": livro["exemplares"],
                "situacao": livro["situacao"],
                "criado_em": livro["criado_em"].isoformat(),
            }
            for livro in db.listar()
        ]
    )


@app.route("/healthz")
def healthz():
    """200 com o banco ativo, 503 sem conexão. Usado pelo pipeline e pelo Render."""
    try:
        db.ping()
        return jsonify({"status": "ok"}), 200
    except Exception as exc:  # noqa: BLE001
        app.logger.warning("Health check falhou: %s", exc)
        return jsonify({"status": "erro", "detalhe": "banco indisponível"}), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
