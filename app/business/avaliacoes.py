from collections import Counter

from sqlalchemy.orm import Session

from app.business.errors import Proibido, RegraInvalida
from app.business.permissions import exigir_admin, exigir_autor_ou_admin, exigir_autor_vinculado, validar_troca_disciplina
from app.infra.pdf import GeradorPdf
from app.models.entities import Avaliacao, Curso, Disciplina, Template, Usuario
from app.models.enums import TipoQuestao
from app.repositories.avaliacoes import AvaliacaoRepository
from app.repositories.base import Repository
from app.repositories.questoes import QuestaoRepository
from app.schemas.api import AvaliacaoCampos, AvaliacaoEntrada, AvaliacaoQuestaoEntrada, TemplateLayout


class AvaliacaoBusiness:
    def __init__(self, session: Session):
        self.session = session
        self.repo = AvaliacaoRepository(session)
        self.questoes = QuestaoRepository(session)
        self.disciplinas = Repository(session, Disciplina)

    def criar(self, ator: Usuario, dados: AvaliacaoEntrada) -> Avaliacao:
        exigir_autor_vinculado(self.session, ator, dados.disciplina_id)
        self.validar_curso(dados)
        self.validar_composicao(dados, dados.questoes)
        avaliacao = self.repo.incluir(**dados.model_dump(exclude={"questoes"}), autor_id=ator.id)
        self.session.flush()
        self.repo.incluir_questoes(avaliacao.id, dados.questoes)
        self.session.commit()
        return avaliacao

    def atualizar(self, ator: Usuario, avaliacao_id: int, dados: AvaliacaoEntrada) -> Avaliacao:
        avaliacao = self.obter_para_edicao(ator, avaliacao_id)
        validar_troca_disciplina(self.session, ator, avaliacao.disciplina_id, dados.disciplina_id)
        self.validar_curso(dados)
        self.validar_composicao(dados, dados.questoes)
        avaliacao.curso_id = dados.curso_id
        avaliacao.disciplina_id = dados.disciplina_id
        avaliacao.semestre = dados.semestre
        avaliacao.docente = dados.docente
        avaliacao.data_avaliacao = dados.data_avaliacao
        avaliacao.data_elaboracao = dados.data_elaboracao
        avaliacao.tipo = dados.tipo
        avaliacao.valor_total = dados.valor_total
        avaliacao.quantidade_abertas = dados.quantidade_abertas
        avaliacao.quantidade_multipla_escolha = dados.quantidade_multipla_escolha
        self.repo.substituir_questoes(avaliacao.id, dados.questoes)
        self.session.commit()
        return avaliacao

    def remover(self, ator: Usuario, avaliacao_id: int) -> None:
        self.repo.remover(self.obter_para_edicao(ator, avaliacao_id))
        self.session.commit()

    def substituir_questoes(
        self, ator: Usuario, avaliacao_id: int, questoes: list[AvaliacaoQuestaoEntrada]
    ) -> Avaliacao:
        avaliacao = self.obter_para_edicao(ator, avaliacao_id)
        self.validar_composicao(avaliacao, questoes)
        self.repo.substituir_questoes(avaliacao.id, questoes)
        self.session.commit()
        return avaliacao

    def listar_todas(self, ator: Usuario, pagina: int, tamanho: int, disciplina_id: int | None):
        exigir_admin(ator)
        return self.repo.listar_filtradas(pagina, tamanho, disciplina_id=disciplina_id)

    def listar_minhas(self, ator: Usuario, pagina: int, tamanho: int, disciplina_id: int | None):
        return self.repo.listar_filtradas(pagina, tamanho, disciplina_id=disciplina_id, autor_id=ator.id)

    def listar_questoes(self, ator: Usuario, avaliacao_id: int, pagina: int, tamanho: int):
        avaliacao = self.repo.obter(avaliacao_id)
        exigir_autor_ou_admin(ator, avaliacao.autor_id)
        return self.repo.listar_questoes(avaliacao.id, pagina, tamanho)

    def gerar_pdf(self, ator: Usuario, avaliacao_id: int, template_id: int) -> bytes:
        avaliacao = self.repo.obter(avaliacao_id, bloquear=True)
        if ator.id != avaliacao.autor_id:
            raise Proibido("Somente o autor da avaliação pode gerar o PDF.")
        template = Repository(self.session, Template).obter(template_id)
        curso = Repository(self.session, Curso).obter(avaliacao.curso_id)
        disciplina = self.disciplinas.obter(avaliacao.disciplina_id)
        questoes = self.repo.questoes_para_pdf(avaliacao.id)
        layout = TemplateLayout.model_validate(template.conteudo)
        return GeradorPdf().gerar(avaliacao, curso, disciplina, questoes, layout)

    def obter_para_edicao(self, ator: Usuario, avaliacao_id: int) -> Avaliacao:
        avaliacao = self.repo.obter(avaliacao_id, bloquear=True)
        exigir_autor_ou_admin(ator, avaliacao.autor_id)
        return avaliacao

    def validar_curso(self, dados: AvaliacaoCampos) -> None:
        disciplina = self.disciplinas.obter(dados.disciplina_id)
        if disciplina.curso_id != dados.curso_id:
            raise RegraInvalida("A disciplina não pertence ao curso informado.")

    def validar_composicao(
        self, avaliacao: Avaliacao | AvaliacaoCampos, itens: list[AvaliacaoQuestaoEntrada]
    ) -> None:
        ids = {item.questao_id for item in itens}
        if len(ids) != len(itens) or len({item.posicao for item in itens}) != len(itens):
            raise RegraInvalida("Cada questão e posição devem aparecer uma única vez.")
        questoes = self.questoes.bloquear_por_ids(ids)
        if ids != questoes.keys() or any(q.disciplina_id != avaliacao.disciplina_id for q in questoes.values()):
            raise RegraInvalida("Todas as questões devem existir e pertencer à disciplina da avaliação.")
        quantidades = Counter(questao.tipo for questao in questoes.values())
        if (
            quantidades[TipoQuestao.ABERTA] != avaliacao.quantidade_abertas
            or quantidades[TipoQuestao.MULTIPLA_ESCOLHA] != avaliacao.quantidade_multipla_escolha
        ):
            raise RegraInvalida("A quantidade de questões de cada tipo deve corresponder à avaliação.")
        for questao in questoes.values():
            questao.utilizada_em_avaliacao = True
