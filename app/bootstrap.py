from pydantic import ValidationError

from app.business.errors import BusinessError
from app.business.usuarios import criar_admin_inicial
from app.core.config import Settings
from app.core.database import criar_banco


def main() -> None:
    try:
        settings = Settings()
        engine, sessoes = criar_banco(settings)
        try:
            with sessoes() as session:
                criado = criar_admin_inicial(session, settings)
        finally:
            engine.dispose()
    except BusinessError as exc:
        raise SystemExit(str(exc)) from None
    except ValidationError:
        raise SystemExit("As variáveis de ambiente do banco, JWT e administrador precisam ser válidas.") from None
    print("Administrador criado." if criado else "Administrador já cadastrado.")


if __name__ == "__main__":
    main()
