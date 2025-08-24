# Import models so Alembic/metadata collectors see them.
from sqlmodel import SQLModel
from db.models.user import User  # noqa: F401
from db.models.password import Password  # noqa: F401
from db.models.user_event import UserEvent  # noqa: F401
from db.models.plan import Plan  # noqa: F401
from db.models.customer import Customer  # noqa: F401

# Access metadata via: from sqlmodel import SQLModel; SQLModel.metadata