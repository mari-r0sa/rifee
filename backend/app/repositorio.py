"""Acesso a public.usuarios e public.reservas."""
from typing import Optional

import psycopg


# ---------- usuarios ----------
def buscar_usuario_por_email(conn: psycopg.Connection, email: str) -> Optional[dict]:
    return conn.execute(
        "SELECT id, email, senha, telefone, admin FROM public.usuarios WHERE lower(email) = lower(%s)",
        (email,),
    ).fetchone()


def buscar_usuario_por_id(conn: psycopg.Connection, usuario_id: int) -> Optional[dict]:
    return conn.execute(
        "SELECT id, email, telefone, admin FROM public.usuarios WHERE id = %s",
        (usuario_id,),
    ).fetchone()


def criar_usuario(conn: psycopg.Connection, email: str, senha_hash: str, telefone: str) -> dict:
    return conn.execute(
        "INSERT INTO public.usuarios (email, senha, telefone, admin) VALUES (%s, %s, %s, false) "
        "RETURNING id, email, telefone, admin",
        (email, senha_hash, telefone),
    ).fetchone()


# ---------- reservas ----------
def listar_numeros_ocupados(conn: psycopg.Connection) -> list[dict]:
    """Retorna apenas numero e dono; sem dados pessoais."""
    return conn.execute(
        "SELECT numero, reservado_por, confirmado FROM public.reservas"
    ).fetchall()


def travar_numero(conn: psycopg.Connection, numero: int) -> None:
    """Lock transacional para evitar reservas simultâneas do mesmo número."""
    conn.execute("SELECT pg_advisory_xact_lock(%s)", (numero,))


def numero_ocupado(conn: psycopg.Connection, numero: int) -> bool:
    return conn.execute(
        "SELECT 1 FROM public.reservas WHERE numero = %s LIMIT 1", (numero,)
    ).fetchone() is not None


def criar_reserva(conn: psycopg.Connection, usuario_id: int, numero: int) -> dict:
    return conn.execute(
        "INSERT INTO public.reservas (reservado_por, numero, confirmado, criado_em) "
        "VALUES (%s, %s, false, now()) RETURNING id, numero, confirmado, criado_em",
        (usuario_id, numero),
    ).fetchone()


def listar_reservas_com_usuarios(conn: psycopg.Connection) -> list[dict]:
    return conn.execute(
        "SELECT r.id, r.numero, r.confirmado, r.criado_em, "
        "u.id AS usuario_id, u.email, u.telefone "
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
