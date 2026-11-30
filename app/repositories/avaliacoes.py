from sqlalchemy import delete, select
from sqlalchemy.orm import joinedload

from app.models.entities import Avaliacao, AvaliacaoQuestao, Questao
from app.repositories.base import Repository, pagina_sql
from app.schemas.api import AvaliacaoQuestaoSaida, Pagina


class AvaliacaoRepository(Repository[Avaliacao]):
    def __init__(self, session):
        super().__init__(session, Avaliacao)

    def listar_filtradas(
        self, pagina: int, tamanho: int, *, disciplina_id: int | None, autor_id: int | None = None
    ) -> Pagina:
        filtros = []
        if disciplina_id is not None:
            filtros.append(Avaliacao.disciplina_id == disciplina_id)
        if autor_id is not None:
            filtros.append(Avaliacao.autor_id == autor_id)
        return self.listar(pagina, tamanho, *filtros)

    def substituir_questoes(self, avaliacao_id: int, questoes) -> None:
        self.session.execute(delete(AvaliacaoQuestao).where(AvaliacaoQuestao.avaliacao_id == avaliacao_id))
        self.incluir_questoes(avaliacao_id, questoes)

    def incluir_questoes(self, avaliacao_id: int, questoes) -> None:
        self.session.add_all(
            AvaliacaoQuestao(avaliacao_id=avaliacao_id, **questao.model_dump()) for questao in questoes
        )

    def listar_questoes(self, avaliacao_id: int, pagina: int, tamanho: int) -> Pagina[AvaliacaoQuestaoSaida]:
        total, linhas = pagina_sql(self.session, self.consulta_questoes(avaliacao_id), pagina, tamanho)
        return Pagina(
            itens=[AvaliacaoQuestaoSaida.model_validate(linha[0]) for linha in linhas],
            pagina=pagina, tamanho=tamanho, total=total,
        )

    def questoes_para_pdf(self, avaliacao_id: int) -> list[AvaliacaoQuestao]:
        consulta = self.consulta_questoes(avaliacao_id).options(
            joinedload(AvaliacaoQuestao.questao).joinedload(Questao.alternativas)
        )
        return list(self.session.scalars(consulta).unique())

    @staticmethod
    def consulta_questoes(avaliacao_id: int):
        return (
            select(AvaliacaoQuestao).where(AvaliacaoQuestao.avaliacao_id == avaliacao_id)
            .order_by(AvaliacaoQuestao.posicao)
        )
