"""Acesso a public.usuarios e public.reservas."""
from typing import Optional

import psycopg


# ---------- usuarios ----------
def buscar_usuario_por_telefone(conn: psycopg.Connection, telefone: str) -> Optional[dict]:
    return conn.execute(
        "SELECT id, nome, senha, telefone, admin FROM public.usuarios WHERE telefone = %s",
        (telefone,),
    ).fetchone()


def buscar_usuario_por_id(conn: psycopg.Connection, usuario_id: int) -> Optional[dict]:
    return conn.execute(
        "SELECT id, nome, telefone, admin FROM public.usuarios WHERE id = %s",
        (usuario_id,),
    ).fetchone()


def criar_usuario(conn: psycopg.Connection, nome: str, telefone: str, senha_hash: str) -> dict:
    return conn.execute(
        "INSERT INTO public.usuarios (nome, telefone, senha, admin) VALUES (%s, %s, %s, false) "
        "RETURNING id, nome, telefone, admin",
        (nome, telefone, senha_hash),
    ).fetchone()


# ---------- reservas ----------
def listar_numeros_ocupados(conn: psycopg.Connection) -> list[dict]:
    """Retorna apenas numero, dono e status; sem dados pessoais."""
    return conn.execute(
        "SELECT numero, reservado_por, confirmado FROM public.reservas"
    ).fetchall()


def travar_numeros(conn: psycopg.Connection, numeros: list[int]) -> None:
    """Locks transacionais em ordem crescente (evita deadlock entre lotes simultâneos)."""
    for n in sorted(numeros):
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (n,))


def numeros_ocupados_entre(conn: psycopg.Connection, numeros: list[int]) -> list[int]:
    linhas = conn.execute(
        "SELECT numero FROM public.reservas WHERE numero = ANY(%s) ORDER BY numero",
        (numeros,),
    ).fetchall()
    return [l["numero"] for l in linhas]


def criar_reserva(conn: psycopg.Connection, usuario_id: int, numero: int) -> dict:
    return conn.execute(
        "INSERT INTO public.reservas (reservado_por, numero, confirmado, criado_em) "
        "VALUES (%s, %s, false, now()) RETURNING id, numero, confirmado, criado_em",
        (usuario_id, numero),
    ).fetchone()


def listar_reservas_com_usuarios(conn: psycopg.Connection) -> list[dict]:
    return conn.execute(
        "SELECT r.id, r.numero, r.confirmado, r.criado_em, "
        "u.id AS usuario_id, u.nome, u.telefone "
        "FROM public.reservas r JOIN public.usuarios u ON u.id = r.reservado_por "
        "ORDER BY r.criado_em DESC"
    ).fetchall()


def aprovar_reserva(conn: psycopg.Connection, reserva_id: int) -> bool:
    cur = conn.execute(
        "UPDATE public.reservas SET confirmado = true WHERE id = %s", (reserva_id,)
    )
    return cur.rowcount > 0


def rejeitar_reserva(conn: psycopg.Connection, reserva_id: int) -> bool:
    cur = conn.execute("DELETE FROM public.reservas WHERE id = %s", (reserva_id,))
    return cur.rowcount > 0
