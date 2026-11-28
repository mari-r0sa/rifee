import os

from dotenv import load_dotenv

load_dotenv()


def _obrigatoria(nome: str) -> str:
    valor = os.getenv(nome)
    if not valor:
        raise RuntimeError(f"Variável de ambiente obrigatória ausente: {nome}")
    return valor


DATABASE_URL = _obrigatoria("DATABASE_URL")
JWT_SECRET = _obrigatoria("JWT_SECRET")
JWT_ALGORITMO = "HS256"
TOKEN_EXPIRA_HORAS = int(os.getenv("TOKEN_EXPIRA_HORAS", "24"))
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:4200").split(",") if o.strip()]

NUMERO_MIN = 1
NUMERO_MAX = 300
PRAZO_PRE_RESERVA_DIAS = 3
