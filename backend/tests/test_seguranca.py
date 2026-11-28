import os
from datetime import datetime, timedelta, timezone

os.environ.setdefault("DATABASE_URL", "postgresql://x:y@localhost/db")
os.environ.setdefault("JWT_SECRET", "segredo-de-teste")

import jwt
import pytest

from app import seguranca


def test_hash_nao_e_texto_puro_e_verifica():
    h = seguranca.gerar_hash_senha("abc123")
    assert h != "abc123" and h.startswith("$2")
    assert seguranca.verificar_senha("abc123", h)
    assert not seguranca.verificar_senha("errada", h)


def test_token_valido_por_24h():
    assert seguranca.decodificar_token(seguranca.criar_token(7)) == 7


def test_token_expira_apos_24h():
    antigo = datetime.now(timezone.utc) - timedelta(hours=24, minutes=1)
    with pytest.raises(jwt.ExpiredSignatureError):
        seguranca.decodificar_token(seguranca.criar_token(7, agora=antigo))
