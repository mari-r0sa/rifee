import pytest

from app.telefone import normalizar_telefone


@pytest.mark.parametrize(
    "entrada",
    ["(11) 99999-9999", "+55 (11) 99999-9999", "11999999999", "5511999999999"],
)
def test_formatos_validos_geram_mesmo_valor(entrada):
    assert normalizar_telefone(entrada) == "5511999999999"


def test_fixo_com_10_digitos():
    assert normalizar_telefone("(11) 3333-4444") == "551133334444"


@pytest.mark.parametrize("entrada", ["", "abc", "1234", "999999999", "5599999999999999"])
def test_invalidos(entrada):
    with pytest.raises(ValueError):
        normalizar_telefone(entrada)
