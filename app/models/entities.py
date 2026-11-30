from datetime import date
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    false,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import Dificuldade, FormatoAula, Perfil, TipoAvaliacao, TipoQuestao, Turno


def enum_coluna(enum):
    return Enum(enum, native_enum=False, create_constraint=True, values_callable=lambda items: [i.value for i in items])


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    nome: Mapped[str] = mapped_column(String(160))
    perfil: Mapped[Perfil] = mapped_column(enum_coluna(Perfil))
    senha_hash: Mapped[str] = mapped_column(String(255))
    versao_token: Mapped[int] = mapped_column(default=0, server_default="0")


class Curso(Base):
    __tablename__ = "cursos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(160))
    descricao: Mapped[str] = mapped_column(Text)
    formato_aula: Mapped[FormatoAula] = mapped_column(enum_coluna(FormatoAula))


class Disciplina(Base):
    __tablename__ = "disciplinas"
    __table_args__ = (
        UniqueConstraint("id", "curso_id", name="uq_disciplina_id_curso_id"),
        CheckConstraint("carga_horaria > 0", name="ck_disciplina_carga_horaria"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(160))
    descricao: Mapped[str] = mapped_column(Text)
    carga_horaria: Mapped[int]
    turno: Mapped[Turno] = mapped_column(enum_coluna(Turno))
    curso_id: Mapped[int] = mapped_column(ForeignKey("cursos.id", ondelete="RESTRICT"), index=True)


class UsuarioCurso(Base):
    __tablename__ = "usuario_curso"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
    curso_id: Mapped[int] = mapped_column(ForeignKey("cursos.id", ondelete="RESTRICT"), primary_key=True, index=True)


class UsuarioDisciplina(Base):
    __tablename__ = "usuario_disciplina"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True)
    disciplina_id: Mapped[int] = mapped_column(
        ForeignKey("disciplinas.id", ondelete="RESTRICT"), primary_key=True, index=True
    )


class Questao(Base):
    __tablename__ = "questoes"

    id: Mapped[int] = mapped_column(primary_key=True)
    autor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="RESTRICT"), index=True)
    disciplina_id: Mapped[int] = mapped_column(ForeignKey("disciplinas.id", ondelete="RESTRICT"), index=True)
    enunciado: Mapped[str] = mapped_column(Text)
    tipo: Mapped[TipoQuestao] = mapped_column(enum_coluna(TipoQuestao))
    dificuldade: Mapped[Dificuldade] = mapped_column(enum_coluna(Dificuldade))
    utilizada_em_avaliacao: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())
    alternativas: Mapped[list["Alternativa"]] = relationship(
        back_populates="questao", cascade="all, delete-orphan", passive_deletes=True, order_by="Alternativa.posicao"
    )


class Alternativa(Base):
    __tablename__ = "alternativas"
    __table_args__ = (
        CheckConstraint("posicao > 0", name="ck_alternativa_posicao"),
        Index(
            "uq_alternativa_correta_por_questao",
            "questao_id",
            unique=True,
            postgresql_where=text("correta"),
        ),
    )

    questao_id: Mapped[int] = mapped_column(ForeignKey("questoes.id", ondelete="CASCADE"), primary_key=True)
    posicao: Mapped[int] = mapped_column(primary_key=True)
    texto: Mapped[str] = mapped_column(Text)
    correta: Mapped[bool]
    questao: Mapped[Questao] = relationship(back_populates="alternativas")


class Avaliacao(Base):
    __tablename__ = "avaliacoes"
    __table_args__ = (
        ForeignKeyConstraint(
            ["disciplina_id", "curso_id"], ["disciplinas.id", "disciplinas.curso_id"],
            name="fk_avaliacao_disciplina_curso", ondelete="RESTRICT",
        ),
        CheckConstraint("valor_total >= 0", name="ck_avaliacao_valor_total"),
        CheckConstraint(
            "quantidade_abertas >= 0 AND quantidade_multipla_escolha >= 0", name="ck_avaliacao_quantidades"
        ),
        Index("ix_avaliacoes_autor_disciplina", "autor_id", "disciplina_id", "id"),
        Index("ix_avaliacoes_disciplina_id_ordem", "disciplina_id", "id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    autor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="RESTRICT"))
    curso_id: Mapped[int] = mapped_column(ForeignKey("cursos.id", ondelete="RESTRICT"), index=True)
    disciplina_id: Mapped[int]
    semestre: Mapped[str] = mapped_column(String(32))
    docente: Mapped[str] = mapped_column(String(160))
    data_avaliacao: Mapped[date]
    data_elaboracao: Mapped[date]
    tipo: Mapped[TipoAvaliacao] = mapped_column(enum_coluna(TipoAvaliacao))
    valor_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    quantidade_abertas: Mapped[int]
    quantidade_multipla_escolha: Mapped[int]


class AvaliacaoQuestao(Base):
    __tablename__ = "avaliacao_questao"
    __table_args__ = (
        CheckConstraint("valor >= 0", name="ck_avaliacao_questao_valor"),
        CheckConstraint("posicao > 0", name="ck_avaliacao_questao_posicao"),
        UniqueConstraint("avaliacao_id", "posicao", name="uq_avaliacao_questao_posicao"),
    )

    avaliacao_id: Mapped[int] = mapped_column(ForeignKey("avaliacoes.id", ondelete="CASCADE"), primary_key=True)
    questao_id: Mapped[int] = mapped_column(ForeignKey("questoes.id", ondelete="RESTRICT"), primary_key=True, index=True)
    valor: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    posicao: Mapped[int]
    questao: Mapped[Questao] = relationship()


class Template(Base):
    __tablename__ = "templates"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(160))
    nome_arquivo: Mapped[str] = mapped_column(String(255))
    conteudo: Mapped[dict] = mapped_column(JSONB)
