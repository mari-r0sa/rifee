import psycopg
from fastapi import APIRouter, Depends, HTTPException, status

from .. import repositorio, schemas
from ..config import NUMERO_MAX, NUMERO_MIN, PIX_CHAVE, PRECO_NUMERO
from ..db import limpar_pre_reservas_expiradas, obter_conexao
from ..deps import usuario_atual

router = APIRouter(prefix="/api", tags=["reservas"])


@router.get("/numeros", response_model=schemas.MapaOut)
def mapa_numeros(
    usuario: dict = Depends(usuario_atual),
    conn: psycopg.Connection = Depends(obter_conexao),
):
    limpar_pre_reservas_expiradas(conn)
    ocupados = {r["numero"]: r for r in repositorio.listar_numeros_ocupados(conn)}
    numeros = []
    minhas = []
    pendentes = 0
    for n in range(NUMERO_MIN, NUMERO_MAX + 1):
        reserva = ocupados.get(n)
        minha = reserva is not None and reserva["reservado_por"] == usuario["id"]
        if minha:
            minhas.append(n)
            if not reserva["confirmado"]:
                pendentes += 1
        numeros.append({"numero": n, "estado": "disponivel" if reserva is None else "ocupado", "minha": minha})
    return {
        "numeros": numeros,
        "minhas_reservas": minhas,
        "valor_unitario": PRECO_NUMERO,
        "pix_chave": PIX_CHAVE,
        "pendentes": pendentes,
        "total_devido": PRECO_NUMERO * pendentes,
    }


@router.post("/reservas", response_model=schemas.ReservaLoteOut, status_code=status.HTTP_201_CREATED)
def solicitar_reservas(
    dados: schemas.ReservaLoteIn,
    usuario: dict = Depends(usuario_atual),
    conn: psycopg.Connection = Depends(obter_conexao),
):
    numeros = dados.numeros
    if not dados.pix_confirmado:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Confirme que fez o PIX antes de enviar a reserva para aprovação.",
        )
    if not numeros:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Selecione ao menos um número.")
    if len(set(numeros)) != len(numeros):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Há números repetidos na seleção.")
    if any(not (NUMERO_MIN <= n <= NUMERO_MAX) for n in numeros):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, f"Os números devem estar entre {NUMERO_MIN} e {NUMERO_MAX}."
        )
    repositorio.travar_numeros(conn, numeros)
    limpar_pre_reservas_expiradas(conn)
    ocupados = repositorio.numeros_ocupados_entre(conn, numeros)
    if ocupados:
        lista = ", ".join(str(n) for n in ocupados)
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"Número(s) não disponível(is): {lista}. Nenhuma reserva foi feita."
        )
    criadas = [repositorio.criar_reserva(conn, usuario["id"], n) for n in sorted(numeros)]
    return {
        "reservas": criadas,
        "valor_unitario": PRECO_NUMERO,
        "quantidade": len(criadas),
        "valor_total": PRECO_NUMERO * len(criadas),
    }
