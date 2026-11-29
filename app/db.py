"""Acesso ao PostgreSQL da Aiven. Toda a lógica de SQL fica aqui.

Tema: acervo de uma biblioteca comunitária.
Entidade principal: livro (tabela "livros").
"""

import os

import psycopg2
from psycopg2.extras import RealDictCursor

# Situações possíveis de um livro (valor gravado no banco -> texto mostrado na tela)
SITUACOES = {
    "disponivel": "Disponível",
    "emprestado": "Emprestado",
    "reservado": "Reservado",
    "manutencao": "Em manutenção",
}

COLUNAS = "id, titulo, autor, ano_publicacao, exemplares, situacao, criado_em"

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
                CREATE TABLE IF NOT EXISTS livros (
                    id              SERIAL PRIMARY KEY,
                    titulo          TEXT NOT NULL,
                    autor           TEXT NOT NULL,
                    ano_publicacao  INTEGER NOT NULL CHECK (ano_publicacao BETWEEN 1450 AND 2100),
                    exemplares      INTEGER NOT NULL CHECK (exemplares BETWEEN 1 AND 999),
                    situacao        TEXT NOT NULL DEFAULT 'disponivel'
                                    CHECK (situacao IN ('disponivel', 'emprestado',
                                                        'reservado', 'manutencao')),
                    criado_em       TIMESTAMPTZ NOT NULL DEFAULT now()
                );
                """
            )
    _schema_ready = True


def listar():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT {COLUNAS} FROM livros ORDER BY titulo, id;")
            return cur.fetchall()


def buscar(livro_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT {COLUNAS} FROM livros WHERE id = %s;", (livro_id,))
            return cur.fetchone()


def criar(dados):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO livros (titulo, autor, ano_publicacao, exemplares, situacao)
                VALUES (%(titulo)s, %(autor)s, %(ano_publicacao)s, %(exemplares)s, %(situacao)s)
                RETURNING id;
                """,
                dados,
            )
            return cur.fetchone()["id"]


def atualizar(livro_id, dados):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE livros
                   SET titulo = %(titulo)s,
                       autor = %(autor)s,
                       ano_publicacao = %(ano_publicacao)s,
                       exemplares = %(exemplares)s,
                       situacao = %(situacao)s
                 WHERE id = %(id)s;
                """,
                {**dados, "id": livro_id},
            )
            return cur.rowcount > 0


def excluir(livro_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM livros WHERE id = %s;", (livro_id,))
            return cur.rowcount > 0


def ping():
    """Usado pelo /healthz: levanta exceção se o banco não responde."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
