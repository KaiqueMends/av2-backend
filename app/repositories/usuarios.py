from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.entities import Curso, Disciplina, Usuario, UsuarioCurso, UsuarioDisciplina
from app.repositories.base import Repository


class UsuarioRepository(Repository[Usuario]):
    def __init__(self, session: Session):
        super().__init__(session, Usuario)

    def por_email(self, email: str) -> Usuario | None:
        return self.session.scalar(select(Usuario).where(Usuario.email == email))

    def por_id(self, usuario_id: int) -> Usuario | None:
        return self.session.get(Usuario, usuario_id)

    def tem_vinculo_disciplina(self, usuario_id: int, disciplina_id: int, *, bloquear: bool = False) -> bool:
        consulta = select(UsuarioDisciplina.usuario_id).where(
            UsuarioDisciplina.usuario_id == usuario_id,
            UsuarioDisciplina.disciplina_id == disciplina_id,
        )
        if bloquear:
            self.session.scalar(select(Usuario.id).where(Usuario.id == usuario_id).with_for_update(
                read=True, key_share=True
            ))
            consulta = consulta.with_for_update(read=True, key_share=True)
        return self.session.scalar(consulta) is not None

    def substituir_vinculos(self, usuario_id: int, cursos_ids: set[int], disciplinas_ids: set[int]) -> None:
        self.session.execute(delete(UsuarioCurso).where(UsuarioCurso.usuario_id == usuario_id))
        self.session.execute(delete(UsuarioDisciplina).where(UsuarioDisciplina.usuario_id == usuario_id))
        self.session.add_all(UsuarioCurso(usuario_id=usuario_id, curso_id=id_) for id_ in sorted(cursos_ids))
        self.session.add_all(UsuarioDisciplina(usuario_id=usuario_id, disciplina_id=id_) for id_ in sorted(disciplinas_ids))

    def ids_cursos_validos(self, ids: set[int]) -> bool:
        return not ids or set(self.session.scalars(select(Curso.id).where(Curso.id.in_(ids)))) == ids

    def ids_disciplinas_validos(self, ids: set[int]) -> bool:
        return not ids or set(self.session.scalars(select(Disciplina.id).where(Disciplina.id.in_(ids)))) == ids
