from app.business.auth import AuthBusiness
from app.business.usuarios import UsuarioBusiness
from app.controllers.dependencies import Configuracao, ParametrosPagina, Sessao, UsuarioAtual
from app.schemas.api import (
    Id,
    LoginEntrada,
    PerfilEntrada,
    Resultado,
    SenhaEntrada,
    UsuarioEntrada,
    VinculosEntrada,
)


class AuthController:
    def login(self, dados: LoginEntrada, session: Sessao, settings: Configuracao):
        return AuthBusiness(session, settings).login(dados)


class UsuarioController:
    def criar(self, dados: UsuarioEntrada, ator: UsuarioAtual, session: Sessao, settings: Configuracao):
        return UsuarioBusiness(session, settings).criar(ator, dados)

    def listar(self, params: ParametrosPagina, ator: UsuarioAtual, session: Sessao, settings: Configuracao):
        return UsuarioBusiness(session, settings).listar(ator, params.pagina, params.tamanho)

    def atualizar_perfil(self, dados: PerfilEntrada, ator: UsuarioAtual, session: Sessao, settings: Configuracao):
        return UsuarioBusiness(session, settings).atualizar_perfil(ator, dados)

    def alterar_senha(self, dados: SenhaEntrada, ator: UsuarioAtual, session: Sessao, settings: Configuracao):
        UsuarioBusiness(session, settings).alterar_senha(ator, dados)
        return Resultado(mensagem="Senha alterada.")

    def resetar_senha(self, id: Id, ator: UsuarioAtual, session: Sessao, settings: Configuracao):
        UsuarioBusiness(session, settings).resetar_senha(ator, id)
        return Resultado(mensagem="Senha redefinida.")

    def remover(self, id: Id, ator: UsuarioAtual, session: Sessao, settings: Configuracao):
        UsuarioBusiness(session, settings).remover(ator, id)
        return Resultado(mensagem="Usuário removido.")

    def atualizar_vinculos(
        self, id: Id, dados: VinculosEntrada, ator: UsuarioAtual, session: Sessao, settings: Configuracao
    ):
        UsuarioBusiness(session, settings).atualizar_vinculos(ator, id, dados)
        return Resultado(mensagem="Vínculos atualizados.")
