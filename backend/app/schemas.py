from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class CadastroIn(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=6, max_length=72)  # limite do bcrypt
    telefone: str = Field(min_length=8, max_length=20)


class LoginIn(BaseModel):
    email: EmailStr
    senha: str = Field(max_length=72)


class UsuarioOut(BaseModel):
    id: int
    email: str
    telefone: str
    admin: bool


class TokenOut(BaseModel):
    token: str
    tipo: str = "bearer"
    expira_em_horas: int
    usuario: UsuarioOut


class ReservaIn(BaseModel):
    # O intervalo 1..300 é validado na rota (resposta 400 em português).
    numero: int


class NumeroOut(BaseModel):
    numero: int
    estado: Literal["disponivel", "ocupado"]
    minha: bool


class MapaOut(BaseModel):
    numeros: list[NumeroOut]
    minhas_reservas: list[int]


class ReservaCriadaOut(BaseModel):
    id: int
    numero: int
    confirmado: bool
    criado_em: datetime


class ReservaAdminOut(BaseModel):
    id: int
    numero: int
    confirmado: bool
    criado_em: datetime
    usuario_id: int
    email: str
    telefone: str
