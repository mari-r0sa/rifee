from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt

from .config import JWT_ALGORITMO, JWT_SECRET, TOKEN_EXPIRA_HORAS


def gerar_hash_senha(senha: str) -> str:
    return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return bcrypt.checkpw(senha.encode("utf-8"), senha_hash.encode("utf-8"))
    except ValueError:
        # hash inválido/não-bcrypt no banco: nunca autentica
        return False


def criar_token(usuario_id: int, agora: Optional[datetime] = None) -> str:
    agora = agora or datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario_id),
        "iat": agora,
        "exp": agora + timedelta(hours=TOKEN_EXPIRA_HORAS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITMO)


def decodificar_token(token: str) -> int:
    """Levanta jwt.PyJWTError se inválido ou expirado."""
    payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITMO], options={"require": ["exp", "sub"]})
    return int(payload["sub"])
