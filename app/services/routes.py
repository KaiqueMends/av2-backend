from fastapi import APIRouter, Depends

from app.controllers.avaliacoes import AvaliacaoController, TemplateController
from app.controllers.catalogo import CursoController, DisciplinaController, QuestaoController
from app.controllers.dependencies import usuario_atual
from app.controllers.usuarios import AuthController, UsuarioController
from app.schemas.api import (
    AlternativaSaida,
    AvaliacaoQuestaoSaida,
    AvaliacaoSaida,
    CursoSaida,
    DisciplinaSaida,
    Pagina,
    PdfSaida,
    QuestaoSaida,
    Resultado,
    TemplateSaida,
    TokenSaida,
    UsuarioSaida,
)


class AuthService:
    def __init__(self):
        controller = AuthController()
        self.router = APIRouter(prefix="/auth", tags=["Autenticação"])
        self.router.post("/login", response_model=TokenSaida)(controller.login)


class UsuarioService:
    def __init__(self):
        controller = UsuarioController()
        self.router = APIRouter(prefix="/usuarios", tags=["Usuários"])
        self.router.get("", response_model=Pagina[UsuarioSaida])(controller.listar)
        self.router.post("", response_model=UsuarioSaida, status_code=201)(controller.criar)
        self.router.put("/me", response_model=UsuarioSaida)(controller.atualizar_perfil)
        self.router.put("/me/senha", response_model=Resultado)(controller.alterar_senha)
        self.router.post("/{id}/reset-senha", response_model=Resultado)(controller.resetar_senha)
        self.router.put("/{id}/vinculos", response_model=Resultado)(controller.atualizar_vinculos)
        self.router.delete("/{id}", response_model=Resultado)(controller.remover)


class CursoService:
    def __init__(self):
        controller = CursoController()
        self.router = APIRouter(prefix="/cursos", tags=["Cursos"])
        self.router.get("", response_model=Pagina[CursoSaida])(controller.listar)
        self.router.post("", response_model=CursoSaida, status_code=201)(controller.criar)
        self.router.put("/{id}", response_model=CursoSaida)(controller.atualizar)
        self.router.delete("/{id}", response_model=Resultado)(controller.remover)


class DisciplinaService:
    def __init__(self):
        controller = DisciplinaController()
        self.router = APIRouter(prefix="/disciplinas", tags=["Disciplinas"])
        self.router.get("", response_model=Pagina[DisciplinaSaida])(controller.listar)
        self.router.post("", response_model=DisciplinaSaida, status_code=201)(controller.criar)
        self.router.put("/{id}", response_model=DisciplinaSaida)(controller.atualizar)
        self.router.delete("/{id}", response_model=Resultado)(controller.remover)


class QuestaoService:
    def __init__(self):
        controller = QuestaoController()
        self.router = APIRouter(prefix="/questoes", tags=["Questões"])
        self.router.get("", response_model=Pagina[QuestaoSaida])(controller.listar)
        self.router.post("", response_model=QuestaoSaida, status_code=201)(controller.criar)
        self.router.get("/{id}/alternativas", response_model=Pagina[AlternativaSaida])(controller.listar_alternativas)
        self.router.put("/{id}", response_model=QuestaoSaida)(controller.atualizar)
        self.router.delete("/{id}", response_model=Resultado)(controller.remover)


class AvaliacaoService:
    def __init__(self):
        controller = AvaliacaoController()
        self.router = APIRouter(prefix="/avaliacoes", tags=["Avaliações"])
        self.router.get("", response_model=Pagina[AvaliacaoSaida])(controller.listar_todas)
        self.router.get("/minhas", response_model=Pagina[AvaliacaoSaida])(controller.listar_minhas)
        self.router.post("", response_model=AvaliacaoSaida, status_code=201)(controller.criar)
        self.router.put("/{id}", response_model=AvaliacaoSaida)(controller.atualizar)
        self.router.delete("/{id}", response_model=Resultado)(controller.remover)
        self.router.get("/{id}/questoes", response_model=Pagina[AvaliacaoQuestaoSaida])(controller.listar_questoes)
        self.router.put("/{id}/questoes", response_model=AvaliacaoSaida)(controller.substituir_questoes)
        self.router.post("/{id}/pdf", response_model=PdfSaida)(controller.gerar_pdf)


class TemplateService:
    def __init__(self):
        controller = TemplateController()
        self.router = APIRouter(prefix="/templates", tags=["Templates"])
        self.router.get("", response_model=Pagina[TemplateSaida])(controller.listar)
        self.router.post("", response_model=TemplateSaida, status_code=201)(controller.criar)
        self.router.put("/{id}", response_model=TemplateSaida)(controller.atualizar)
        self.router.delete("/{id}", response_model=Resultado)(controller.remover)


def montar_rotas() -> APIRouter:
    api = APIRouter(prefix="/api/v1")
    api.include_router(AuthService().router)

    privadas = APIRouter(dependencies=[Depends(usuario_atual)])
    for service in (UsuarioService, CursoService, DisciplinaService, QuestaoService, AvaliacaoService, TemplateService):
        privadas.include_router(service().router)
    api.include_router(privadas)
    return api
