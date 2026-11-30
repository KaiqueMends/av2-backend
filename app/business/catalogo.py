from sqlalchemy.orm import Session

from app.business.errors import Conflito
from app.business.permissions import exigir_admin
from app.models.entities import Avaliacao, Curso, Disciplina, Questao, Usuario, UsuarioCurso, UsuarioDisciplina
from app.repositories.base import Repository
from app.schemas.api import CursoEntrada, DisciplinaEntrada


class CursoBusiness:
    def __init__(self, session: Session):
        self.session = session
        self.repo = Repository(session, Curso)

    def listar(self, pagina: int, tamanho: int):
        return self.repo.listar(pagina, tamanho)

    def criar(self, ator: Usuario, dados: CursoEntrada) -> Curso:
        exigir_admin(ator)
        curso = self.repo.incluir(**dados.model_dump())
        self.session.commit()
        return curso

    def atualizar(self, ator: Usuario, curso_id: int, dados: CursoEntrada) -> Curso:
        exigir_admin(ator)
        curso = self.repo.obter(curso_id, bloquear=True)
        curso.nome = dados.nome
        curso.descricao = dados.descricao
        curso.formato_aula = dados.formato_aula
        self.session.commit()
        return curso

    def remover(self, ator: Usuario, curso_id: int) -> None:
        exigir_admin(ator)
        curso = self.repo.obter(curso_id, bloquear=True)
        if (
            Repository(self.session, Disciplina).existe(Disciplina.curso_id == curso_id)
            or Repository(self.session, UsuarioCurso).existe(UsuarioCurso.curso_id == curso_id)
        ):
            raise Conflito("O curso possui disciplinas, avaliações ou usuários associados.")
        self.repo.remover(curso)
        self.session.commit()


class DisciplinaBusiness:
    def __init__(self, session: Session):
        self.session = session
        self.repo = Repository(session, Disciplina)
        self.cursos = Repository(session, Curso)

    def listar(self, pagina: int, tamanho: int, curso_id: int | None = None):
        if curso_id is None:
            return self.repo.listar(pagina, tamanho)
        return self.repo.listar(pagina, tamanho, Disciplina.curso_id == curso_id)

    def criar(self, ator: Usuario, dados: DisciplinaEntrada) -> Disciplina:
        exigir_admin(ator)
        self.cursos.obter(dados.curso_id)
        disciplina = self.repo.incluir(**dados.model_dump())
        self.session.commit()
        return disciplina

    def atualizar(self, ator: Usuario, disciplina_id: int, dados: DisciplinaEntrada) -> Disciplina:
        exigir_admin(ator)
        disciplina = self.repo.obter(disciplina_id, bloquear=True)
        self.cursos.obter(dados.curso_id)
        disciplina.nome = dados.nome
        disciplina.descricao = dados.descricao
        disciplina.carga_horaria = dados.carga_horaria
        disciplina.turno = dados.turno
        disciplina.curso_id = dados.curso_id
        self.session.commit()
        return disciplina

    def remover(self, ator: Usuario, disciplina_id: int) -> None:
        exigir_admin(ator)
        disciplina = self.repo.obter(disciplina_id, bloquear=True)
        if (
            Repository(self.session, Questao).existe(Questao.disciplina_id == disciplina_id)
            or Repository(self.session, Avaliacao).existe(Avaliacao.disciplina_id == disciplina_id)
            or Repository(self.session, UsuarioDisciplina).existe(UsuarioDisciplina.disciplina_id == disciplina_id)
        ):
            raise Conflito("A disciplina possui questões, avaliações ou usuários associados.")
        self.repo.remover(disciplina)
        self.session.commit()
