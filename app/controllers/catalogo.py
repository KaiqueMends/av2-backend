from app.business.catalogo import CursoBusiness, DisciplinaBusiness
from app.business.questoes import QuestaoBusiness
from app.controllers.dependencies import ParametrosPagina, Sessao, UsuarioAtual
from app.schemas.api import CursoEntrada, DisciplinaEntrada, Id, QuestaoEntrada, Resultado


class CursoController:
    def listar(self, params: ParametrosPagina, session: Sessao):
        return CursoBusiness(session).listar(params.pagina, params.tamanho)

    def criar(self, dados: CursoEntrada, ator: UsuarioAtual, session: Sessao):
        return CursoBusiness(session).criar(ator, dados)

    def atualizar(self, id: Id, dados: CursoEntrada, ator: UsuarioAtual, session: Sessao):
        return CursoBusiness(session).atualizar(ator, id, dados)

    def remover(self, id: Id, ator: UsuarioAtual, session: Sessao):
        CursoBusiness(session).remover(ator, id)
        return Resultado(mensagem="Curso removido.")


class DisciplinaController:
    def listar(self, params: ParametrosPagina, session: Sessao, curso_id: Id | None = None):
        return DisciplinaBusiness(session).listar(params.pagina, params.tamanho, curso_id)

    def criar(self, dados: DisciplinaEntrada, ator: UsuarioAtual, session: Sessao):
        return DisciplinaBusiness(session).criar(ator, dados)

    def atualizar(self, id: Id, dados: DisciplinaEntrada, ator: UsuarioAtual, session: Sessao):
        return DisciplinaBusiness(session).atualizar(ator, id, dados)

    def remover(self, id: Id, ator: UsuarioAtual, session: Sessao):
        DisciplinaBusiness(session).remover(ator, id)
        return Resultado(mensagem="Disciplina removida.")


class QuestaoController:
    def listar(self, disciplina_id: Id, params: ParametrosPagina, ator: UsuarioAtual, session: Sessao):
        return QuestaoBusiness(session).listar(ator, disciplina_id, params.pagina, params.tamanho)

    def listar_alternativas(self, id: Id, params: ParametrosPagina, ator: UsuarioAtual, session: Sessao):
        return QuestaoBusiness(session).listar_alternativas(ator, id, params.pagina, params.tamanho)

    def criar(self, dados: QuestaoEntrada, ator: UsuarioAtual, session: Sessao):
        return QuestaoBusiness(session).criar(ator, dados)

    def atualizar(self, id: Id, dados: QuestaoEntrada, ator: UsuarioAtual, session: Sessao):
        return QuestaoBusiness(session).atualizar(ator, id, dados)

    def remover(self, id: Id, ator: UsuarioAtual, session: Sessao):
        QuestaoBusiness(session).remover(ator, id)
        return Resultado(mensagem="Questão removida.")
