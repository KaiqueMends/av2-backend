from sqlalchemy import func, select

from app.models.entities import Alternativa, Questao
from app.repositories.base import Repository, pagina_sql
from app.schemas.api import AlternativaSaida, Pagina, QuestaoSaida


class QuestaoRepository(Repository[Questao]):
    def __init__(self, session):
        super().__init__(session, Questao)

    def bloquear_por_ids(self, ids: set[int]) -> dict[int, Questao]:
        if not ids:
            return {}
        consulta = select(Questao).where(Questao.id.in_(ids)).order_by(Questao.id).with_for_update()
        return {questao.id: questao for questao in self.session.scalars(consulta)}

    def listar_disciplina(self, disciplina_id: int, pagina: int, tamanho: int) -> Pagina[QuestaoSaida]:
        filtro = Questao.disciplina_id == disciplina_id
        total = self.session.scalar(select(func.count()).select_from(Questao).where(filtro))
        quantidade = select(func.count()).where(Alternativa.questao_id == Questao.id).scalar_subquery()
        consulta = (
            select(Questao, quantidade).where(filtro).order_by(Questao.id)
            .limit(tamanho).offset((pagina - 1) * tamanho)
        )
        itens = [
            QuestaoSaida.model_validate(questao).model_copy(update={"quantidade_alternativas": contagem})
            for questao, contagem in self.session.execute(consulta)
        ]
        return Pagina(itens=itens, pagina=pagina, tamanho=tamanho, total=total)

    def listar_alternativas(self, questao_id: int, pagina: int, tamanho: int) -> Pagina[AlternativaSaida]:
        consulta = select(Alternativa).where(Alternativa.questao_id == questao_id).order_by(Alternativa.posicao)
        total, linhas = pagina_sql(self.session, consulta, pagina, tamanho)
        return Pagina(
            itens=[AlternativaSaida.model_validate(linha[0]) for linha in linhas],
            pagina=pagina, tamanho=tamanho, total=total,
        )

