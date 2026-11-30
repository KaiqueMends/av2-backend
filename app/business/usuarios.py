from pydantic import TypeAdapter, ValidationError
from sqlalchemy.orm import Session

from app.business.errors import ConfiguracaoIndisponivel, Conflito, Proibido, RegraInvalida
from app.business.permissions import exigir_admin
from app.core.config import Settings
from app.core.security import senhas
from app.models.entities import Avaliacao, Questao, Usuario
from app.models.enums import Perfil
from app.repositories.base import Repository
from app.repositories.usuarios import UsuarioRepository
from app.schemas.api import PerfilEntrada, Senha, SenhaEntrada, UsuarioEntrada, VinculosEntrada


class UsuarioBusiness:
    def __init__(self, session: Session, settings: Settings):
        self.session = session
        self.repo = UsuarioRepository(session)
        self.settings = settings

    def criar(self, ator: Usuario, dados: UsuarioEntrada) -> Usuario:
        exigir_admin(ator)
        return self.cadastrar(dados)

    def cadastrar(self, dados: UsuarioEntrada) -> Usuario:
        email = dados.email.casefold()
        self.validar_email_livre(email)
        usuario = self.repo.incluir(
            email=email, nome=dados.nome, perfil=dados.perfil, senha_hash=senhas.hash(dados.senha.get_secret_value())
        )
        self.session.commit()
        return usuario

    def listar(self, ator: Usuario, pagina: int, tamanho: int):
        exigir_admin(ator)
        return self.repo.listar(pagina, tamanho)

    def atualizar_perfil(self, ator: Usuario, dados: PerfilEntrada) -> Usuario:
        usuario = self.repo.obter(ator.id, bloquear=True)
        email = dados.email.casefold()
        if email != usuario.email:
            self.validar_email_livre(email)
        usuario.nome = dados.nome
        usuario.email = email
        self.session.commit()
        return usuario

    def alterar_senha(self, ator: Usuario, dados: SenhaEntrada) -> None:
        usuario = self.repo.obter(ator.id, bloquear=True)
        if not senhas.verify(dados.senha_anterior.get_secret_value(), usuario.senha_hash):
            raise RegraInvalida("A senha anterior está incorreta.")
        self.gravar_senha(usuario, dados.nova_senha.get_secret_value())

    def resetar_senha(self, ator: Usuario, usuario_id: int) -> None:
        exigir_admin(ator)
        self.exigir_outro_usuario(ator, usuario_id)
        usuario = self.repo.obter(usuario_id, bloquear=True)
        try:
            senha_padrao = TypeAdapter(Senha).validate_python(self.settings.senha_padrao)
        except ValidationError:
            raise ConfiguracaoIndisponivel("Configure uma senha padrão de 8 a 256 caracteres.") from None
        self.gravar_senha(usuario, senha_padrao.get_secret_value())

    def remover(self, ator: Usuario, usuario_id: int) -> None:
        exigir_admin(ator)
        self.exigir_outro_usuario(ator, usuario_id)
        usuario = self.repo.obter(usuario_id, bloquear=True)
        if (
            Repository(self.session, Questao).existe(Questao.autor_id == usuario_id)
            or Repository(self.session, Avaliacao).existe(Avaliacao.autor_id == usuario_id)
        ):
            raise Conflito("O usuário possui questões ou avaliações de sua autoria.")
        self.repo.remover(usuario)
        self.session.commit()

    def atualizar_vinculos(self, ator: Usuario, usuario_id: int, dados: VinculosEntrada) -> None:
        exigir_admin(ator)
        self.repo.obter(usuario_id, bloquear=True)
        cursos_ids = set(dados.cursos_ids)
        disciplinas_ids = set(dados.disciplinas_ids)
        if not self.repo.ids_cursos_validos(cursos_ids):
            raise RegraInvalida("Identificador de curso inexistente.")
        if not self.repo.ids_disciplinas_validos(disciplinas_ids):
            raise RegraInvalida("Identificador de disciplina inexistente.")
        self.repo.substituir_vinculos(usuario_id, cursos_ids, disciplinas_ids)
        self.session.commit()

    def validar_email_livre(self, email: str) -> None:
        if self.repo.por_email(email) is not None:
            raise Conflito("O e-mail já está cadastrado.")

    def gravar_senha(self, usuario: Usuario, senha: str) -> None:
        usuario.senha_hash = senhas.hash(senha)
        usuario.versao_token += 1
        self.session.commit()

    @staticmethod
    def exigir_outro_usuario(ator: Usuario, usuario_id: int) -> None:
        if ator.id == usuario_id:
            raise Proibido("Esta operação é destinada a outro usuário.")


def criar_admin_inicial(session: Session, settings: Settings) -> bool:
    if not settings.admin_email or not settings.admin_nome or not settings.admin_senha:
        raise ConfiguracaoIndisponivel("Defina ADMIN_EMAIL, ADMIN_NOME e ADMIN_SENHA.")
    usuario = UsuarioRepository(session).por_email(settings.admin_email.casefold())
    if usuario is not None:
        if usuario.perfil != Perfil.ADMIN:
            raise Conflito("O e-mail configurado já pertence a um usuário sem perfil admin.")
        return False
    UsuarioBusiness(session, settings).cadastrar(
        UsuarioEntrada(
            email=settings.admin_email, nome=settings.admin_nome, senha=settings.admin_senha, perfil=Perfil.ADMIN
        )
    )
    return True
