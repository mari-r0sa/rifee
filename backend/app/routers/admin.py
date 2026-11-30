import psycopg
from fastapi import APIRouter, Depends, HTTPException, status

from .. import repositorio, schemas
from ..config import PRECO_NUMERO
from ..db import limpar_pre_reservas_expiradas, obter_conexao
from ..deps import somente_admin

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(somente_admin)])

_NAO_ENCONTRADA = "Reserva não encontrada (pode ter expirado)."


@router.get("/reservas", response_model=list[schemas.ReservaAdminOut])
def listar_reservas(conn: psycopg.Connection = Depends(obter_conexao)):
    limpar_pre_reservas_expiradas(conn)
    return [
        {**r, "valor_unitario": PRECO_NUMERO}
        for r in repositorio.listar_reservas_com_usuarios(conn)
    ]


@router.post("/reservas/{reserva_id}/aprovar")
def aprovar(reserva_id: int, conn: psycopg.Connection = Depends(obter_conexao)):
    limpar_pre_reservas_expiradas(conn)
    if not repositorio.aprovar_reserva(conn, reserva_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, _NAO_ENCONTRADA)
    return {"mensagem": "Reserva aprovada."}


@router.post("/reservas/{reserva_id}/rejeitar")
def rejeitar(reserva_id: int, conn: psycopg.Connection = Depends(obter_conexao)):
    if not repositorio.rejeitar_reserva(conn, reserva_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, _NAO_ENCONTRADA)
    return {"mensagem": "Reserva rejeitada; número liberado."}
