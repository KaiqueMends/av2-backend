from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.business.auth import AuthBusiness
from app.business.errors import CredenciaisInvalidas
from app.core.config import Settings
from app.models.entities import Usuario


def obter_sessao(request: Request) -> Iterator[Session]:
    with request.app.state.sessoes() as session:
        yield session


def obter_settings(request: Request) -> Settings:
    return request.app.state.settings


Sessao = Annotated[Session, Depends(obter_sessao)]
Configuracao = Annotated[Settings, Depends(obter_settings)]
Credencial = Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))]


def usuario_atual(credencial: Credencial, session: Sessao, settings: Configuracao) -> Usuario:
    if credencial is None:
        raise CredenciaisInvalidas("Informe um token Bearer.")
    return AuthBusiness(session, settings).usuario_autenticado(credencial.credentials)


UsuarioAtual = Annotated[Usuario, Depends(usuario_atual)]


class Paginacao:
    def __init__(
        self,
        pagina: Annotated[int, Query(ge=1, le=2_147_483_647)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=100)] = 20,
    ):
        self.pagina = pagina
        self.tamanho = tamanho


ParametrosPagina = Annotated[Paginacao, Depends()]
