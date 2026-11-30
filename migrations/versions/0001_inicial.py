"""Cria as tabelas de usuários, catálogo, avaliações e templates."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'cursos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nome', sa.String(length=160), nullable=False),
        sa.Column('descricao', sa.Text(), nullable=False),
        sa.Column(
            'formato_aula',
            sa.Enum('presencial', 'EAD', 'semipresencial', name='formatoaula', native_enum=False, create_constraint=True),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_table(
        'templates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nome', sa.String(length=160), nullable=False),
        sa.Column('nome_arquivo', sa.String(length=255), nullable=False),
        sa.Column('conteudo', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_table(
        'usuarios',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=254), nullable=False),
        sa.Column('nome', sa.String(length=160), nullable=False),
        sa.Column('perfil', sa.Enum('admin', 'autor', name='perfil', native_enum=False, create_constraint=True), nullable=False),
        sa.Column('senha_hash', sa.String(length=255), nullable=False),
        sa.Column('versao_token', sa.Integer(), server_default='0', nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    op.create_table(
        'disciplinas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nome', sa.String(length=160), nullable=False),
        sa.Column('descricao', sa.Text(), nullable=False),
        sa.Column('carga_horaria', sa.Integer(), nullable=False),
        sa.Column('turno', sa.Enum('vespertino', 'noturno', name='turno', native_enum=False, create_constraint=True), nullable=False),
        sa.Column('curso_id', sa.Integer(), nullable=False),
        sa.CheckConstraint('carga_horaria > 0', name='ck_disciplina_carga_horaria'),
        sa.ForeignKeyConstraint(['curso_id'], ['cursos.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('id', 'curso_id', name='uq_disciplina_id_curso_id'),
    )
    op.create_index(op.f('ix_disciplinas_curso_id'), 'disciplinas', ['curso_id'], unique=False)
    op.create_table(
        'usuario_curso',
        sa.Column('usuario_id', sa.Integer(), nullable=False),
        sa.Column('curso_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['curso_id'], ['cursos.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('usuario_id', 'curso_id'),
    )
    op.create_index(op.f('ix_usuario_curso_curso_id'), 'usuario_curso', ['curso_id'], unique=False)
    op.create_table(
        'avaliacoes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('autor_id', sa.Integer(), nullable=False),
        sa.Column('curso_id', sa.Integer(), nullable=False),
        sa.Column('disciplina_id', sa.Integer(), nullable=False),
        sa.Column('semestre', sa.String(length=32), nullable=False),
        sa.Column('docente', sa.String(length=160), nullable=False),
        sa.Column('data_avaliacao', sa.Date(), nullable=False),
        sa.Column('data_elaboracao', sa.Date(), nullable=False),
        sa.Column(
            'tipo',
            sa.Enum(
                'AV1', 'AV1-SEGUNDA-CHAMADA', 'AV1-ADAPTADA', 'AV1-ADAPTADA-SEGUNDA-CHAMADA',
                'AV2', 'AV2-SEGUNDA-CHAMADA', 'AV2-ADAPTADA', 'AV2-ADAPTADA-SEGUNDA-CHAMADA',
                'FINAL', 'FINAL-SEGUNDA-CHAMADA', 'FINAL-ADAPTADA', 'FINAL-ADAPTADA-SEGUNDA-CHAMADA',
                name='tipoavaliacao', native_enum=False, create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column('valor_total', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('quantidade_abertas', sa.Integer(), nullable=False),
        sa.Column('quantidade_multipla_escolha', sa.Integer(), nullable=False),
        sa.CheckConstraint('quantidade_abertas >= 0 AND quantidade_multipla_escolha >= 0', name='ck_avaliacao_quantidades'),
        sa.CheckConstraint('valor_total >= 0', name='ck_avaliacao_valor_total'),
        sa.ForeignKeyConstraint(['autor_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['curso_id'], ['cursos.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(
            ['disciplina_id', 'curso_id'], ['disciplinas.id', 'disciplinas.curso_id'],
            name='fk_avaliacao_disciplina_curso', ondelete='RESTRICT',
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_avaliacoes_autor_disciplina', 'avaliacoes', ['autor_id', 'disciplina_id', 'id'], unique=False)
    op.create_index(op.f('ix_avaliacoes_curso_id'), 'avaliacoes', ['curso_id'], unique=False)
    op.create_index('ix_avaliacoes_disciplina_id_ordem', 'avaliacoes', ['disciplina_id', 'id'], unique=False)
    op.create_table(
        'questoes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('autor_id', sa.Integer(), nullable=False),
        sa.Column('disciplina_id', sa.Integer(), nullable=False),
        sa.Column('enunciado', sa.Text(), nullable=False),
        sa.Column('tipo', sa.Enum('aberta', 'multipla_escolha', name='tipoquestao', native_enum=False, create_constraint=True), nullable=False),
        sa.Column('dificuldade', sa.Enum('facil', 'media', 'dificil', name='dificuldade', native_enum=False, create_constraint=True), nullable=False),
        sa.Column('utilizada_em_avaliacao', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.ForeignKeyConstraint(['autor_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['disciplina_id'], ['disciplinas.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_questoes_autor_id'), 'questoes', ['autor_id'], unique=False)
    op.create_index(op.f('ix_questoes_disciplina_id'), 'questoes', ['disciplina_id'], unique=False)
    op.create_table(
        'usuario_disciplina',
        sa.Column('usuario_id', sa.Integer(), nullable=False),
        sa.Column('disciplina_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['disciplina_id'], ['disciplinas.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('usuario_id', 'disciplina_id'),
    )
    op.create_index(op.f('ix_usuario_disciplina_disciplina_id'), 'usuario_disciplina', ['disciplina_id'], unique=False)
    op.create_table(
        'alternativas',
        sa.Column('questao_id', sa.Integer(), nullable=False),
        sa.Column('posicao', sa.Integer(), nullable=False),
        sa.Column('texto', sa.Text(), nullable=False),
        sa.Column('correta', sa.Boolean(), nullable=False),
        sa.CheckConstraint('posicao > 0', name='ck_alternativa_posicao'),
        sa.ForeignKeyConstraint(['questao_id'], ['questoes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('questao_id', 'posicao'),
    )
    op.create_index('uq_alternativa_correta_por_questao', 'alternativas', ['questao_id'], unique=True, postgresql_where=sa.text('correta'))
    op.create_table(
        'avaliacao_questao',
        sa.Column('avaliacao_id', sa.Integer(), nullable=False),
        sa.Column('questao_id', sa.Integer(), nullable=False),
        sa.Column('valor', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('posicao', sa.Integer(), nullable=False),
        sa.CheckConstraint('posicao > 0', name='ck_avaliacao_questao_posicao'),
        sa.CheckConstraint('valor >= 0', name='ck_avaliacao_questao_valor'),
        sa.ForeignKeyConstraint(['avaliacao_id'], ['avaliacoes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['questao_id'], ['questoes.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('avaliacao_id', 'questao_id'),
        sa.UniqueConstraint('avaliacao_id', 'posicao', name='uq_avaliacao_questao_posicao'),
    )
    op.create_index(op.f('ix_avaliacao_questao_questao_id'), 'avaliacao_questao', ['questao_id'], unique=False)


def downgrade() -> None:
    op.drop_table('avaliacao_questao')
    op.drop_table('alternativas')
    op.drop_table('usuario_disciplina')
    op.drop_table('questoes')
    op.drop_table('avaliacoes')
    op.drop_table('usuario_curso')
    op.drop_table('disciplinas')
    op.drop_table('usuarios')
    op.drop_table('templates')
    op.drop_table('cursos')
