# Import models so Alembic/metadata collectors see them.
from sqlmodel import SQLModel
from .models.user import User  # noqa: F401
from .models.password import Password  # noqa: F401
from .models.user_event import UserEvent  # noqa: F401
from .models.plan import Plan  # noqa: F401
from .models.customer import Customer  # noqa: F401

# Access metadata via: from sqlmodel import SQLModel; SQLModel.metadata