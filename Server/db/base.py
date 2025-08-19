# Import models so Alembic/metadata collectors see them.
from Server.db.models.user import User  # noqa: F401
from Server.db.models.password import Password  # noqa: F401
from Server.db.models.user_event import UserEvent  # noqa: F401
from Server.db.models.plan import Plan  # noqa: F401
from Server.db.models.customer import Customer  # noqa: F401

# Access metadata via: from sqlmodel import SQLModel; SQLModel.metadata