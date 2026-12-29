from alembic import context

from app.db.base import Base
from app.db.session import engine
from app.models import product  # noqa: F401  (registers the table)

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
