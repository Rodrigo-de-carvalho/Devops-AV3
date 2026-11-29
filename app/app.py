"""
Microcrédito Fácil — CRUD do Projeto 0 (DevOps, AV3).

Cadastro de pedidos de microcrédito de pequenos empreendedores, guardados no
PostgreSQL gerenciado da Aiven. Campos do tema: solicitante, atividade do
negócio, valor pedido (número), data do pedido (data) e situação (status).
Mantém as quatro operações de CRUD e o /healthz do modelo.
"""

import logging
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.logger.setLevel(logging.INFO)

VALOR_MAXIMO = Decimal("100000")


@app.before_request
def preparar_banco():
    # O health check testa o banco por conta própria e não pode falhar aqui.
    if request.path != "/healthz":
        db.ensure_schema()


@app.template_filter("moeda")
def moeda(valor):
    """Formata 1234.5 como R$ 1.234,50."""
    texto = f"{Decimal(valor):,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


@app.template_filter("data_br")
def data_br(valor):
    return valor.strftime("%d/%m/%Y")


def ler_formulario():
    """Valida os campos enviados pelo formulário. Responde 400 se algo estiver errado."""
    solicitante = request.form.get("solicitante", "").strip()
    atividade = request.form.get("atividade", "").strip()
    valor_texto = request.form.get("valor", "").strip().replace(",", ".")
    data_texto = request.form.get("data_pedido", "").strip()
    status = request.form.get("status", "em_analise").strip()

    if not solicitante:
        abort(400, "O nome do solicitante é obrigatório.")
    if not atividade:
        abort(400, "A atividade do negócio é obrigatória.")
    try:
        valor = Decimal(valor_texto)
    except InvalidOperation:
        abort(400, "Valor inválido.")
    if not valor.is_finite() or valor <= 0 or valor > VALOR_MAXIMO:
        abort(400, "O valor deve ser maior que zero e no máximo R$ 100.000,00.")
    try:
        data_pedido = date.fromisoformat(data_texto)
    except ValueError:
        abort(400, "Data do pedido inválida.")
    if status not in db.STATUS:
        abort(400, "Situação inválida.")

    return {
        "solicitante": solicitante[:120],
        "atividade": atividade[:120],
        "valor": valor.quantize(Decimal("0.01")),
        "data_pedido": data_pedido,
        "status": status,
    }


@app.route("/")
def index():
    return render_template(
        "index.html",
        solicitacoes=db.listar(),
        status=db.STATUS,
        hoje=date.today().isoformat(),
    )


@app.route("/solicitacoes", methods=["POST"])
def criar():
    db.criar(ler_formulario())
    return redirect(url_for("index"))


@app.route("/solicitacoes/<int:solicitacao_id>/editar")
def editar(solicitacao_id):
    solicitacao = db.buscar(solicitacao_id)
    if solicitacao is None:
        abort(404)
    return render_template("editar.html", s=solicitacao, status=db.STATUS)


@app.route("/solicitacoes/<int:solicitacao_id>", methods=["POST"])
def atualizar(solicitacao_id):
    if not db.atualizar(solicitacao_id, ler_formulario()):
        abort(404)
    return redirect(url_for("index"))


@app.route("/solicitacoes/<int:solicitacao_id>/excluir", methods=["POST"])
def excluir(solicitacao_id):
    if not db.excluir(solicitacao_id):
        abort(404)
    return redirect(url_for("index"))


@app.route("/api/solicitacoes")
def api_solicitacoes():
    return jsonify(
        [
            {
                "id": s["id"],
                "solicitante": s["solicitante"],
                "atividade": s["atividade"],
                "valor": str(s["valor"]),
                "data_pedido": s["data_pedido"].isoformat(),
                "status": s["status"],
                "criado_em": s["criado_em"].isoformat(),
            }
            for s in db.listar()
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
