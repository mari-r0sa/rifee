import os
from decimal import Decimal, InvalidOperation

from dotenv import load_dotenv

load_dotenv()


def _obrigatoria(nome: str) -> str:
    valor = os.getenv(nome)
    if not valor:
        raise RuntimeError(f"Variável de ambiente obrigatória ausente: {nome}")
    return valor


def _preco(bruto: str) -> Decimal:
    try:
        preco = Decimal(bruto.replace(",", "."))
    except InvalidOperation:
        raise RuntimeError(f"PRECO_NUMERO inválido: {bruto!r}")
    if preco < 0:
        raise RuntimeError("PRECO_NUMERO não pode ser negativo.")
    return preco


DATABASE_URL = _obrigatoria("DATABASE_URL")
JWT_SECRET = _obrigatoria("JWT_SECRET")
JWT_ALGORITMO = "HS256"
TOKEN_EXPIRA_HORAS = int(os.getenv("TOKEN_EXPIRA_HORAS", "24"))
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:4200").split(",") if o.strip()]
PRECO_NUMERO = _preco(os.getenv("PRECO_NUMERO", "50"))
PIX_CHAVE = os.getenv("PIX_CHAVE", "47988941886")

NUMERO_MIN = 1
NUMERO_MAX = 200
PRAZO_PRE_RESERVA_DIAS = 3
