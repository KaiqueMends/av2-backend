from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import Settings

senhas = PasswordHash.recommended()
HASH_DE_COMPARACAO = senhas.hash("comparacao-de-credencial-inexistente")


def criar_token(usuario_id: int, versao: int, settings: Settings) -> str:
    agora = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": str(usuario_id), "ver": versao, "iat": agora, "exp": agora + timedelta(minutes=settings.jwt_minutos)},
        settings.jwt_secret.get_secret_value(),
        algorithm="HS256",
    )


def ler_token(token: str, settings: Settings) -> tuple[int, int]:
    dados = jwt.decode(
        token,
        settings.jwt_secret.get_secret_value(),
        algorithms=["HS256"],
        options={"require": ["sub", "ver", "iat", "exp"]},
    )
    return int(dados["sub"]), int(dados["ver"])
