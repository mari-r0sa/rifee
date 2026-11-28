import jwt
import psycopg
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import repositorio
from .db import obter_conexao
from .seguranca import decodificar_token

_bearer = HTTPBearer(auto_error=False)


def usuario_atual(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer),
    conn: psycopg.Connection = Depends(obter_conexao),
) -> dict:
    erro = HTTPException(status.HTTP_401_UNAUTHORIZED, "Não autenticado ou sessão expirada.")
    if cred is None:
        raise erro
    try:
        usuario_id = decodificar_token(cred.credentials)
    except (jwt.PyJWTError, ValueError):
        raise erro
    usuario = repositorio.buscar_usuario_por_id(conn, usuario_id)
    if usuario is None:
        raise erro
    return usuario


def somente_admin(usuario: dict = Depends(usuario_atual)) -> dict:
    if not usuario["admin"]:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Acesso restrito a administradores.")
    return usuario
