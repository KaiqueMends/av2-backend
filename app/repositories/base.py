from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.business.errors import NaoEncontrado
from app.core.database import Base
from app.schemas.api import Pagina


class Repository[T: Base]:
    def __init__(self, session: Session, modelo: type[T]):
        self.session = session
        self.modelo = modelo

    def obter(self, id_: int, *, bloquear: bool = False) -> T:
        registro = self.session.get(self.modelo, id_, with_for_update=bloquear, populate_existing=bloquear)
        if registro is None:
            raise NaoEncontrado("Registro não encontrado.")
        return registro

    def listar(self, pagina: int, tamanho: int, *filtros) -> Pagina[T]:
        consulta = select(self.modelo).where(*filtros)
        total, itens = pagina_sql(self.session, consulta.order_by(self.modelo.id), pagina, tamanho)
        return Pagina(itens=[linha[0] for linha in itens], pagina=pagina, tamanho=tamanho, total=total)

    def incluir(self, **dados) -> T:
        registro = self.modelo(**dados)
        self.session.add(registro)
        return registro

    def remover(self, registro: T) -> None:
        self.session.delete(registro)

    def existe(self, *filtros) -> bool:
        consulta = select(self.modelo).where(*filtros).exists()
        return bool(self.session.scalar(select(consulta)))


def pagina_sql(session: Session, consulta, pagina: int, tamanho: int):
    total = session.scalar(select(func.count()).select_from(consulta.order_by(None).subquery()))
    itens = session.execute(consulta.limit(tamanho).offset((pagina - 1) * tamanho)).all()
    return total, itens
