from sqlalchemy.orm import Session

from app.business.permissions import exigir_admin
from app.models.entities import Template, Usuario
from app.repositories.base import Repository
from app.schemas.api import TemplateEntrada


class TemplateBusiness:
    def __init__(self, session: Session):
        self.session = session
        self.repo = Repository(session, Template)

    def listar(self, pagina: int, tamanho: int):
        return self.repo.listar(pagina, tamanho)

    def criar(self, ator: Usuario, dados: TemplateEntrada) -> Template:
        exigir_admin(ator)
        template = self.repo.incluir(**dados.model_dump())
        self.session.commit()
        return template

    def atualizar(self, ator: Usuario, template_id: int, dados: TemplateEntrada) -> Template:
        exigir_admin(ator)
        template = self.repo.obter(template_id, bloquear=True)
        template.nome = dados.nome
        template.nome_arquivo = dados.nome_arquivo
        template.conteudo = dados.conteudo.model_dump()
        self.session.commit()
        return template

    def remover(self, ator: Usuario, template_id: int) -> None:
        exigir_admin(ator)
        self.repo.remover(self.repo.obter(template_id, bloquear=True))
        self.session.commit()
