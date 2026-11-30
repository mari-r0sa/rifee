import os
from decimal import Decimal

os.environ.setdefault("DATABASE_URL", "postgresql://x:y@localhost/db")
os.environ.setdefault("JWT_SECRET", "segredo-de-teste")

import pytest

from app.config import ler_preco
from app.routers.reservas import calcular_total
from app.telefone import normalizar_telefone


@pytest.mark.parametrize(
    "entrada",
    ["(11) 99999-9999", "+55 (11) 99999-9999", "11999999999", "5511999999999", "55 11 99999 9999"],
)
def test_normaliza_celular(entrada):
    assert normalizar_telefone(entrada) == "5511999999999"


def test_normaliza_fixo():
    assert normalizar_telefone("(11) 3333-4444") == "551133334444"


@pytest.mark.parametrize("entrada", ["", "abc", "12345", "999999999999999"])
def test_telefone_invalido(entrada):
    with pytest.raises(ValueError):
        normalizar_telefone(entrada)


def test_preco_padrao_e_invalidos():
    assert ler_preco(None) == Decimal("50.00")
    assert ler_preco("12,5") == Decimal("12.50")
    with pytest.raises(RuntimeError):
        ler_preco("abc")
    with pytest.raises(RuntimeError):
        ler_preco("-1")


def test_total():
    assert calcular_total(3, Decimal("50")) == Decimal("150")
