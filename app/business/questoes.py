from sqlalchemy.orm import Session

from app.business.errors import Conflito, RegraInvalida
from app.business.permissions import exigir_autor_ou_admin, exigir_autor_vinculado, exigir_vinculo, validar_troca_disciplina
from app.models.entities import Alternativa, AvaliacaoQuestao, Disciplina, Questao, Usuario
from app.models.enums import TipoQuestao
from app.repositories.base import Repository
from app.repositories.questoes import QuestaoRepository
from app.schemas.api import QuestaoEntrada, QuestaoSaida


class QuestaoBusiness:
    def __init__(self, session: Session):
        self.session = session
        self.repo = QuestaoRepository(session)
        self.disciplinas = Repository(session, Disciplina)

    def criar(self, ator: Usuario, dados: QuestaoEntrada) -> QuestaoSaida:
        exigir_autor_vinculado(self.session, ator, dados.disciplina_id)
        alternativas = self.construir_alternativas(dados)
        questao = self.repo.incluir(
            **dados.model_dump(exclude={"alternativas", "posicao_correta"}),
            autor_id=ator.id, alternativas=alternativas,
        )
        self.session.commit()
        return self.resposta(questao)

    def atualizar(self, ator: Usuario, questao_id: int, dados: QuestaoEntrada) -> QuestaoSaida:
        questao = self.repo.obter(questao_id, bloquear=True)
        exigir_autor_ou_admin(ator, questao.autor_id)
        validar_troca_disciplina(self.session, ator, questao.disciplina_id, dados.disciplina_id)
        self.disciplinas.obter(dados.disciplina_id)
        alternativas = self.construir_alternativas(dados)
        altera_composicao = questao.disciplina_id != dados.disciplina_id or questao.tipo != dados.tipo
        if altera_composicao and Repository(self.session, AvaliacaoQuestao).existe(
            AvaliacaoQuestao.questao_id == questao.id
        ):
            raise Conflito("A mudança de tipo ou de disciplina invalidaria uma avaliação existente.")
        questao.disciplina_id = dados.disciplina_id
        questao.enunciado = dados.enunciado
        questao.tipo = dados.tipo
        questao.dificuldade = dados.dificuldade
        questao.alternativas.clear()
        self.session.flush()
        questao.alternativas = alternativas
        self.session.commit()
        return self.resposta(questao)

    def remover(self, ator: Usuario, questao_id: int) -> None:
        questao = self.repo.obter(questao_id, bloquear=True)
        exigir_autor_ou_admin(ator, questao.autor_id)
        if questao.utilizada_em_avaliacao:
            raise Conflito("A questão já foi usada em uma avaliação.")
        self.repo.remover(questao)
        self.session.commit()

    def listar(self, ator: Usuario, disciplina_id: int, pagina: int, tamanho: int):
        exigir_vinculo(self.session, ator.id, disciplina_id)
        return self.repo.listar_disciplina(disciplina_id, pagina, tamanho)

    def listar_alternativas(self, ator: Usuario, questao_id: int, pagina: int, tamanho: int):
        questao = self.repo.obter(questao_id)
        exigir_vinculo(self.session, ator.id, questao.disciplina_id)
        return self.repo.listar_alternativas(questao_id, pagina, tamanho)

    @staticmethod
    def construir_alternativas(dados: QuestaoEntrada) -> list[Alternativa]:
        if dados.tipo == TipoQuestao.ABERTA:
            if dados.alternativas or dados.posicao_correta is not None:
                raise RegraInvalida("Questões abertas não aceitam alternativas.")
            return []
        if len(dados.alternativas) < 2:
            raise RegraInvalida("Informe pelo menos duas alternativas.")
        if dados.posicao_correta is None or dados.posicao_correta > len(dados.alternativas):
            raise RegraInvalida("Informe a posição da alternativa correta.")
        return [
            Alternativa(posicao=posicao, texto=texto, correta=posicao == dados.posicao_correta)
            for posicao, texto in enumerate(dados.alternativas, start=1)
        ]

    @staticmethod
    def resposta(questao: Questao) -> QuestaoSaida:
        return QuestaoSaida.model_validate(questao).model_copy(
            update={"quantidade_alternativas": len(questao.alternativas)}
        )
