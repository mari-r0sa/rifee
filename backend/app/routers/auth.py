import psycopg
from fastapi import APIRouter, Depends, HTTPException, status

from .. import repositorio, schemas
from ..config import TOKEN_EXPIRA_HORAS
from ..db import obter_conexao
from ..deps import usuario_atual
from ..seguranca import criar_token, gerar_hash_senha, verificar_senha

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Hash fictício para igualar o tempo de resposta quando o telefone não existe.
_HASH_FALSO = gerar_hash_senha("senha-falsa")

_JA_CADASTRADO = "Telefone já cadastrado."


@router.post("/cadastro", response_model=schemas.UsuarioOut, status_code=status.HTTP_201_CREATED)
def cadastro(dados: schemas.CadastroIn, conn: psycopg.Connection = Depends(obter_conexao)):
    if repositorio.buscar_usuario_por_telefone(conn, dados.telefone):
        raise HTTPException(status.HTTP_409_CONFLICT, _JA_CADASTRADO)
    try:
        # admin sempre false no cadastro público
        return repositorio.criar_usuario(conn, dados.nome, dados.telefone, gerar_hash_senha(dados.senha))
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status.HTTP_409_CONFLICT, _JA_CADASTRADO)


@router.post("/login", response_model=schemas.TokenOut)
def login(dados: schemas.LoginIn, conn: psycopg.Connection = Depends(obter_conexao)):
    usuario = repositorio.buscar_usuario_por_telefone(conn, dados.telefone)
    hash_alvo = usuario["senha"] if usuario else _HASH_FALSO
    ok = verificar_senha(dados.senha, hash_alvo)
    if not usuario or not ok:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Telefone ou senha inválidos.")
    return {
        "token": criar_token(usuario["id"]),
        "expira_em_horas": TOKEN_EXPIRA_HORAS,
        "usuario": {k: usuario[k] for k in ("id", "nome", "telefone", "admin")},
    }


@router.get("/me", response_model=schemas.UsuarioOut)
def me(usuario: dict = Depends(usuario_atual)):
    return usuario
