"""Cria ou promove um administrador.

Uso: python criar_admin.py "Nome" "(11) 99999-9999"
A senha é pedida no terminal (não fica no histórico).
"""
import getpass
import sys

import psycopg

from app.config import DATABASE_URL
from app.seguranca import gerar_hash_senha
from app.telefone import normalizar_telefone


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit('Uso: python criar_admin.py "Nome" "telefone"')
    nome = " ".join(sys.argv[1].split())
    try:
        telefone = normalizar_telefone(sys.argv[2])
    except ValueError as e:
        sys.exit(str(e))
    senha = getpass.getpass("Senha do administrador: ")
    if len(senha) < 6:
        sys.exit("A senha deve ter ao menos 6 caracteres.")
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            "INSERT INTO public.usuarios (nome, telefone, senha, admin) VALUES (%s, %s, %s, true) "
            "ON CONFLICT (telefone) DO UPDATE SET senha = EXCLUDED.senha, nome = EXCLUDED.nome, admin = true",
            (nome, telefone, gerar_hash_senha(senha)),
        )
    print(f"Administrador pronto. Login: {telefone}")


if __name__ == "__main__":
    main()
