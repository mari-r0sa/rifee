from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from .telefone import normalizar_telefone


class _ComTelefone(BaseModel):
    telefone: str

    @field_validator("telefone")
    @classmethod
    def _normalizar(cls, v: str) -> str:
        return normalizar_telefone(v)


class CadastroIn(_ComTelefone):
    nome: str = Field(min_length=2, max_length=100)
    senha: str = Field(min_length=6, max_length=72)  # limite do bcrypt

    @field_validator("nome")
    @classmethod
    def _limpar_nome(cls, v: str) -> str:
        v = " ".join(v.split())
        if len(v) < 2:
            raise ValueError("Informe o nome.")
        return v


class LoginIn(_ComTelefone):
    senha: str = Field(max_length=72)


class UsuarioOut(BaseModel):
    id: int
    nome: str
    telefone: str
    admin: bool


class TokenOut(BaseModel):
    token: str
    tipo: str = "bearer"
    expira_em_horas: int
    usuario: UsuarioOut


class ReservaLoteIn(BaseModel):
    # O intervalo 1..200 é validado na rota (resposta 400 em português).
    numeros: list[int]
    # O usuário declara que já fez o PIX; sem isso a reserva não é enviada ao admin.
    pix_confirmado: bool = False


class NumeroOut(BaseModel):
    numero: int
    estado: Literal["disponivel", "ocupado"]
    minha: bool


class MapaOut(BaseModel):
    numeros: list[NumeroOut]
    minhas_reservas: list[int]
    valor_unitario: Decimal
    pix_chave: str
    pendentes: int
    total_devido: Decimal


class ReservaCriadaOut(BaseModel):
    id: int
    numero: int
    confirmado: bool
    criado_em: datetime


class ReservaLoteOut(BaseModel):
    reservas: list[ReservaCriadaOut]
    valor_unitario: Decimal
    quantidade: int
    valor_total: Decimal


class ReservaAdminOut(BaseModel):
    id: int
    numero: int
    confirmado: bool
    criado_em: datetime
    usuario_id: int
    nome: str
    telefone: str
    valor_unitario: Decimal
