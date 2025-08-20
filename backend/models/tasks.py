import uuid

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from models.base import Base


class TaskModel(Base):
    __tablename__ = "tasks"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column()
    description: Mapped[str] = mapped_column(
        nullable=True,
        default=""
    )

    status: Mapped[str] = mapped_column(nullable=False)
