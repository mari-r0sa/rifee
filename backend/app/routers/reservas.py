import psycopg
from fastapi import APIRouter, Depends, HTTPException, status

from .. import repositorio, schemas
from ..config import NUMERO_MAX, NUMERO_MIN
from ..db import limpar_pre_reservas_expiradas, obter_conexao
from ..deps import usuario_atual

router = APIRouter(prefix="/api", tags=["reservas"])


@router.get("/numeros", response_model=schemas.MapaOut)
def mapa_numeros(
    usuario: dict = Depends(usuario_atual),
    conn: psycopg.Connection = Depends(obter_conexao),
):
    limpar_pre_reservas_expiradas(conn)
    ocupados = {r["numero"]: r["reservado_por"] for r in repositorio.listar_numeros_ocupados(conn)}
    numeros = []
    minhas = []
    for n in range(NUMERO_MIN, NUMERO_MAX + 1):
        dono = ocupados.get(n)
        minha = dono == usuario["id"]
        if minha:
            minhas.append(n)
        numeros.append({"numero": n, "estado": "disponivel" if dono is None else "ocupado", "minha": minha})
    return {"numeros": numeros, "minhas_reservas": minhas}


@router.post("/reservas", response_model=schemas.ReservaCriadaOut, status_code=status.HTTP_201_CREATED)
def solicitar_reserva(
    dados: schemas.ReservaIn,
    usuario: dict = Depends(usuario_atual),
    conn: psycopg.Connection = Depends(obter_conexao),
):
    if not (NUMERO_MIN <= dados.numero <= NUMERO_MAX):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, f"O número deve estar entre {NUMERO_MIN} e {NUMERO_MAX}."
        )
    repositorio.travar_numero(conn, dados.numero)
    limpar_pre_reservas_expiradas(conn)
    if repositorio.numero_ocupado(conn, dados.numero):
        raise HTTPException(status.HTTP_409_CONFLICT, "Este número não está mais disponível.")
    return repositorio.criar_reserva(conn, usuario["id"], dados.numero)
