"""Cria ou promove um administrador.

Uso: python criar_admin.py email@exemplo.com telefone
A senha é pedida no terminal (não fica no histórico).
"""
import getpass
import sys

import psycopg

from app.config import DATABASE_URL
from app.seguranca import gerar_hash_senha


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("Uso: python criar_admin.py email telefone")
    email, telefone = sys.argv[1], sys.argv[2]
    senha = getpass.getpass("Senha do administrador: ")
    if len(senha) < 6:
        sys.exit("A senha deve ter ao menos 6 caracteres.")
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            "INSERT INTO public.usuarios (email, senha, telefone, admin) VALUES (%s, %s, %s, true) "
            "ON CONFLICT (email) DO UPDATE SET senha = EXCLUDED.senha, admin = true",
            (email, gerar_hash_senha(senha), telefone),
        )
    print("Administrador pronto.")


if __name__ == "__main__":
    main()
