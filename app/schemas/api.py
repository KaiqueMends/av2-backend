from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, StringConstraints

from app.models.enums import Dificuldade, FormatoAula, Perfil, TipoAvaliacao, TipoQuestao, Turno

Id = Annotated[int, Field(gt=0, le=2_147_483_647)]
Contagem = Annotated[int, Field(ge=0, le=2_147_483_647)]
Pontos = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]
SEM_NULO = r"^[^\x00]*$"
Nome = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160, pattern=SEM_NULO)]
Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20_000, pattern=SEM_NULO)]
Senha = Annotated[SecretStr, Field(min_length=8, max_length=256)]
NomeArquivo = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=6, max_length=255, pattern=r'^[^/\\:*?"<>|\x00-\x1f]+\.json$'),
]


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Saida(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Pagina[T](Saida):
    itens: list[T]
    pagina: int
    tamanho: int
    total: int


class Resultado(Saida):
    mensagem: str


class LoginEntrada(Entrada):
    email: EmailStr
    senha: Annotated[SecretStr, Field(min_length=1, max_length=256)]


class TokenSaida(Saida):
    access_token: str
    token_type: str = "bearer"


class PerfilEntrada(Entrada):
    nome: Nome
    email: EmailStr


class UsuarioEntrada(PerfilEntrada):
    perfil: Perfil
    senha: Senha


class UsuarioSaida(Saida):
    id: int
    nome: str
    email: str
    perfil: Perfil


class SenhaEntrada(Entrada):
    senha_anterior: Annotated[SecretStr, Field(min_length=1, max_length=256)]
    nova_senha: Senha


class VinculosEntrada(Entrada):
    cursos_ids: list[Id]
    disciplinas_ids: list[Id]


class CursoEntrada(Entrada):
    nome: Nome
    descricao: Texto
    formato_aula: FormatoAula


class CursoSaida(CursoEntrada, Saida):
    id: int


class DisciplinaEntrada(Entrada):
    nome: Nome
    descricao: Texto
    carga_horaria: Id
    turno: Turno
    curso_id: Id


class DisciplinaSaida(DisciplinaEntrada, Saida):
    id: int


class QuestaoCampos(Entrada):
    disciplina_id: Id
    enunciado: Texto
    tipo: TipoQuestao
    dificuldade: Dificuldade


class QuestaoEntrada(QuestaoCampos):
    alternativas: list[Texto] = Field(default_factory=list)
    posicao_correta: Id | None = None


class QuestaoSaida(QuestaoCampos, Saida):
    id: int
    autor_id: int
    quantidade_alternativas: int = 0


class AlternativaSaida(Saida):
    posicao: int
    texto: str
    correta: bool


class AvaliacaoCampos(Entrada):
    curso_id: Id
    disciplina_id: Id
    semestre: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=32, pattern=SEM_NULO)]
    docente: Nome
    data_avaliacao: date
    data_elaboracao: date
    tipo: TipoAvaliacao
    valor_total: Pontos
    quantidade_abertas: Contagem
    quantidade_multipla_escolha: Contagem


class AvaliacaoQuestaoEntrada(Entrada):
    questao_id: Id
    valor: Pontos
    posicao: Id


class ComposicaoEntrada(Entrada):
    questoes: list[AvaliacaoQuestaoEntrada]


class AvaliacaoEntrada(AvaliacaoCampos, ComposicaoEntrada):
    pass


class AvaliacaoSaida(AvaliacaoCampos, Saida):
    id: int
    autor_id: int


class AvaliacaoQuestaoSaida(Saida):
    questao_id: int
    posicao: int
    valor: Decimal


class TemplateLayout(Entrada):
    titulo: Nome = "Avaliação"
    cabecalho: Annotated[str, StringConstraints(max_length=500, pattern=SEM_NULO)] = ""
    rodape: Annotated[str, StringConstraints(max_length=500, pattern=SEM_NULO)] = ""
    tamanho_fonte: int = Field(default=11, ge=8, le=24)
    margem_mm: int = Field(default=20, ge=10, le=40)
    linhas_resposta: int = Field(default=3, ge=0, le=12)
    exibir_pontuacao: bool = True


class TemplateEntrada(Entrada):
    nome: Nome
    nome_arquivo: NomeArquivo
    conteudo: TemplateLayout


class TemplateSaida(Saida):
    id: int
    nome: str
    nome_arquivo: str


class PdfEntrada(Entrada):
    template_id: Id


class PdfSaida(Saida):
    nome_arquivo: str
    tipo_midia: str = "application/pdf"
    conteudo_base64: str
