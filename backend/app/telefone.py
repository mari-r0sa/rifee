import re


def normalizar_telefone(valor: str) -> str:
    """Normaliza para 55 + DDD + número, só dígitos (ex.: 5511999999999).

    Levanta ValueError (mensagem em português) se o telefone for inválido.
    """
    digitos = re.sub(r"\D", "", valor or "")
    if len(digitos) in (10, 11):
        digitos = "55" + digitos
    if not (digitos.startswith("55") and len(digitos) in (12, 13)):
        raise ValueError("Telefone inválido. Informe DDD e número, ex.: (11) 99999-9999.")
    return digitos
