from sqlalchemy.orm import Session

from app.business.errors import Proibido
from app.models.entities import Usuario
from app.models.enums import Perfil
from app.repositories.usuarios import UsuarioRepository


def exigir_admin(usuario: Usuario) -> None:
    if usuario.perfil != Perfil.ADMIN:
        raise Proibido("Esta operação exige perfil admin.")


def exigir_autor_ou_admin(usuario: Usuario, autor_id: int) -> None:
    if usuario.perfil != Perfil.ADMIN and usuario.id != autor_id:
        raise Proibido("Esta operação exige autoria ou perfil admin.")


def exigir_vinculo(
    session: Session, usuario_id: int, disciplina_id: int, *, bloquear: bool = False
) -> None:
    if not UsuarioRepository(session).tem_vinculo_disciplina(usuario_id, disciplina_id, bloquear=bloquear):
        raise Proibido("O usuário precisa estar vinculado à disciplina.")


def exigir_autor_vinculado(session: Session, usuario: Usuario, disciplina_id: int) -> None:
    if usuario.perfil != Perfil.AUTOR:
        raise Proibido("Esta operação exige perfil autor.")
    exigir_vinculo(session, usuario.id, disciplina_id, bloquear=True)


def validar_troca_disciplina(session: Session, ator: Usuario, origem: int, destino: int) -> None:
    if destino != origem and ator.perfil == Perfil.AUTOR:
        exigir_vinculo(session, ator.id, destino, bloquear=True)
