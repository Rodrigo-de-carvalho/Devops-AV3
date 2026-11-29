"""Acesso ao PostgreSQL da Aiven. Toda a lógica de SQL fica aqui.

Tema: pedidos de microcrédito para pequenos empreendedores.
Entidade principal: solicitacao (tabela "solicitacoes").
"""

import os

import psycopg2
from psycopg2.extras import RealDictCursor

# Situações possíveis de um pedido (valor gravado no banco -> texto mostrado na tela)
STATUS = {
    "em_analise": "Em análise",
    "aprovado": "Aprovado",
    "negado": "Negado",
    "quitado": "Quitado",
}

COLUNAS = "id, solicitante, atividade, valor, data_pedido, status, criado_em"

_schema_ready = False


def get_connection():
    """Abre uma conexão nova. A URI vem da variável de ambiente AIVEN_DB_URL."""
    url = os.environ.get("AIVEN_DB_URL")
    if not url:
        raise RuntimeError("AIVEN_DB_URL não configurada")
    return psycopg2.connect(url, cursor_factory=RealDictCursor, connect_timeout=10)


def ensure_schema():
    """Cria a tabela na primeira vez que o app é usado."""
    global _schema_ready
    if _schema_ready:
        return
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS solicitacoes (
                    id           SERIAL PRIMARY KEY,
                    solicitante  TEXT NOT NULL,
                    atividade    TEXT NOT NULL,
                    valor        NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
                    data_pedido  DATE NOT NULL,
                    status       TEXT NOT NULL DEFAULT 'em_analise'
                                 CHECK (status IN ('em_analise', 'aprovado', 'negado', 'quitado')),
                    criado_em    TIMESTAMPTZ NOT NULL DEFAULT now()
                );
                """
            )
    _schema_ready = True


def listar():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT {COLUNAS} FROM solicitacoes ORDER BY data_pedido DESC, id DESC;")
            return cur.fetchall()


def buscar(solicitacao_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT {COLUNAS} FROM solicitacoes WHERE id = %s;", (solicitacao_id,))
            return cur.fetchone()


def criar(dados):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO solicitacoes (solicitante, atividade, valor, data_pedido, status)
                VALUES (%(solicitante)s, %(atividade)s, %(valor)s, %(data_pedido)s, %(status)s)
                RETURNING id;
                """,
                dados,
            )
            return cur.fetchone()["id"]


def atualizar(solicitacao_id, dados):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE solicitacoes
                   SET solicitante = %(solicitante)s,
                       atividade = %(atividade)s,
                       valor = %(valor)s,
                       data_pedido = %(data_pedido)s,
                       status = %(status)s
                 WHERE id = %(id)s;
                """,
                {**dados, "id": solicitacao_id},
            )
            return cur.rowcount > 0


def excluir(solicitacao_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM solicitacoes WHERE id = %s;", (solicitacao_id,))
            return cur.rowcount > 0


def ping():
    """Usado pelo /healthz: levanta exceção se o banco não responde."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
