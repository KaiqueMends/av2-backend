from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from app.business.errors import CredenciaisInvalidas
from app.core.config import Settings
from app.core.security import HASH_DE_COMPARACAO, criar_token, ler_token, senhas
from app.models.entities import Usuario
from app.repositories.usuarios import UsuarioRepository
from app.schemas.api import LoginEntrada, TokenSaida


class AuthBusiness:
    def __init__(self, session: Session, settings: Settings):
        self.repo = UsuarioRepository(session)
        self.settings = settings

    def login(self, dados: LoginEntrada) -> TokenSaida:
        usuario = self.repo.por_email(dados.email.casefold())
        hash_senha = usuario.senha_hash if usuario else HASH_DE_COMPARACAO
        senha_valida = senhas.verify(dados.senha.get_secret_value(), hash_senha)
        if usuario is None or not senha_valida:
            raise CredenciaisInvalidas("E-mail ou senha inválidos.")
        return TokenSaida(access_token=criar_token(usuario.id, usuario.versao_token, self.settings))

    def usuario_autenticado(self, token: str) -> Usuario:
        try:
            usuario_id, versao = ler_token(token, self.settings)
        except (InvalidTokenError, TypeError, ValueError) as exc:
            raise CredenciaisInvalidas("Token inválido ou expirado.") from exc
        if not 0 < usuario_id <= 2_147_483_647:
            raise CredenciaisInvalidas("Identificador do usuário inválido.")
        usuario = self.repo.por_id(usuario_id)
        if usuario is None or usuario.versao_token != versao:
            raise CredenciaisInvalidas("Sessão encerrada. Faça login novamente.")
        return usuario
