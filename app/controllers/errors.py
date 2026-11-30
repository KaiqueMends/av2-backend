import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from app.business.errors import (
    BusinessError,
    ConfiguracaoIndisponivel,
    Conflito,
    CredenciaisInvalidas,
    NaoEncontrado,
    Proibido,
    RegraInvalida,
)

logger = logging.getLogger(__name__)

STATUS_BUSINESS = {
    CredenciaisInvalidas: HTTPStatus.UNAUTHORIZED,
    Proibido: HTTPStatus.FORBIDDEN,
    NaoEncontrado: HTTPStatus.NOT_FOUND,
    Conflito: HTTPStatus.CONFLICT,
    RegraInvalida: HTTPStatus.UNPROCESSABLE_ENTITY,
    ConfiguracaoIndisponivel: HTTPStatus.SERVICE_UNAVAILABLE,
}


def tratar_business(request: Request, exc: BusinessError) -> JSONResponse:
    status = STATUS_BUSINESS[type(exc)]
    headers = {"WWW-Authenticate": "Bearer"} if status == HTTPStatus.UNAUTHORIZED else None
    return JSONResponse({"detail": str(exc)}, status_code=status, headers=headers)


def tratar_validacao(request: Request, exc: RequestValidationError) -> JSONResponse:
    erros = [{"campo": erro["loc"], "mensagem": erro["msg"]} for erro in exc.errors()]
    return JSONResponse({"detail": erros}, status_code=422)


def tratar_integridade(request: Request, exc: IntegrityError) -> JSONResponse:
    codigo = getattr(exc.orig, "sqlstate", None)
    mensagens = {
        "23001": "A operação conflita com registros relacionados.",
        "23503": "A operação conflita com registros relacionados.",
        "23505": "A operação produziria um registro duplicado.",
        "23514": "Os dados violam uma regra de integridade.",
    }
    if codigo in mensagens:
        return JSONResponse({"detail": mensagens[codigo]}, status_code=409)
    return tratar_erro_interno(request, exc)


def tratar_http(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)


def tratar_erro_interno(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Falha interna em %s %s (%s)", request.method, request.url.path, type(exc).__name__)
    return JSONResponse({"detail": "Falha interna do servidor."}, status_code=500)


def configurar_erros(app: FastAPI) -> None:
    app.add_exception_handler(BusinessError, tratar_business)
    app.add_exception_handler(RequestValidationError, tratar_validacao)
    app.add_exception_handler(IntegrityError, tratar_integridade)
    app.add_exception_handler(HTTPException, tratar_http)
    app.add_exception_handler(Exception, tratar_erro_interno)
