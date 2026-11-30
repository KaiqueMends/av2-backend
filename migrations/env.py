from alembic import context

from app.core.config import DatabaseSettings
from app.core.database import criar_banco
from app.models.entities import Base

target_metadata = Base.metadata

if context.is_offline_mode():
    context.configure(
        dialect_name="postgresql", target_metadata=target_metadata, literal_binds=True, compare_server_default=True
    )
    with context.begin_transaction():
        context.run_migrations()
else:
    engine, _ = criar_banco(DatabaseSettings())
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=target_metadata, compare_server_default=True)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
