from base64 import b64encode

from app.business.avaliacoes import AvaliacaoBusiness
from app.business.templates import TemplateBusiness
from app.controllers.dependencies import ParametrosPagina, Sessao, UsuarioAtual
from app.schemas.api import AvaliacaoEntrada, ComposicaoEntrada, Id, PdfEntrada, PdfSaida, Resultado, TemplateEntrada


class AvaliacaoController:
    def criar(self, dados: AvaliacaoEntrada, ator: UsuarioAtual, session: Sessao):
        return AvaliacaoBusiness(session).criar(ator, dados)

    def atualizar(self, id: Id, dados: AvaliacaoEntrada, ator: UsuarioAtual, session: Sessao):
        return AvaliacaoBusiness(session).atualizar(ator, id, dados)

    def remover(self, id: Id, ator: UsuarioAtual, session: Sessao):
        AvaliacaoBusiness(session).remover(ator, id)
        return Resultado(mensagem="Avaliação removida.")

    def substituir_questoes(self, id: Id, dados: ComposicaoEntrada, ator: UsuarioAtual, session: Sessao):
        return AvaliacaoBusiness(session).substituir_questoes(ator, id, dados.questoes)

    def listar_todas(
        self, params: ParametrosPagina, ator: UsuarioAtual, session: Sessao, disciplina_id: Id | None = None
    ):
        return AvaliacaoBusiness(session).listar_todas(ator, params.pagina, params.tamanho, disciplina_id)

    def listar_minhas(
        self, params: ParametrosPagina, ator: UsuarioAtual, session: Sessao, disciplina_id: Id | None = None
    ):
        return AvaliacaoBusiness(session).listar_minhas(ator, params.pagina, params.tamanho, disciplina_id)

    def listar_questoes(self, id: Id, params: ParametrosPagina, ator: UsuarioAtual, session: Sessao):
        return AvaliacaoBusiness(session).listar_questoes(ator, id, params.pagina, params.tamanho)

    def gerar_pdf(self, id: Id, dados: PdfEntrada, ator: UsuarioAtual, session: Sessao):
        pdf = AvaliacaoBusiness(session).gerar_pdf(ator, id, dados.template_id)
        return PdfSaida(nome_arquivo=f"avaliacao-{id}.pdf", conteudo_base64=b64encode(pdf).decode("ascii"))


class TemplateController:
    def listar(self, params: ParametrosPagina, session: Sessao):
        return TemplateBusiness(session).listar(params.pagina, params.tamanho)

    def criar(self, dados: TemplateEntrada, ator: UsuarioAtual, session: Sessao):
        return TemplateBusiness(session).criar(ator, dados)

    def atualizar(self, id: Id, dados: TemplateEntrada, ator: UsuarioAtual, session: Sessao):
        return TemplateBusiness(session).atualizar(ator, id, dados)

    def remover(self, id: Id, ator: UsuarioAtual, session: Sessao):
        TemplateBusiness(session).remover(ator, id)
        return Resultado(mensagem="Template removido.")
