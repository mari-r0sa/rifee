from typing import Iterator

import psycopg
from psycopg.rows import dict_row

from .config import DATABASE_URL, PRAZO_PRE_RESERVA_DIAS


def obter_conexao() -> Iterator[psycopg.Connection]:
    """Dependência FastAPI: uma conexão por requisição, com commit/rollback."""
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        yield conn


def limpar_pre_reservas_expiradas(conn: psycopg.Connection) -> int:
    """Remove pré-reservas não confirmadas com mais de 3 dias, liberando os números."""
    cur = conn.execute(
        "DELETE FROM public.reservas "
        "WHERE confirmado = false AND criado_em < now() - make_interval(days => %s)",
        (PRAZO_PRE_RESERVA_DIAS,),
    )
    return cur.rowcount
