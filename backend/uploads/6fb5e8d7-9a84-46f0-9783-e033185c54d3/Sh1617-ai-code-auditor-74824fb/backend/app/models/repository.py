from sqlalchemy import Column, String, Integer, Text, DateTime, JSON
from sqlalchemy.sql import func

from app.database.database import Base


class Repository(Base):
    __tablename__ = "repositories"

    repository_id = Column(
        String(36),
        primary_key=True,
        index=True
    )

    repository_path = Column(
        Text,
        nullable=False
    )

    total_files = Column(
        Integer,
        nullable=False,
        default=0
    )

    files = Column(
        JSON,
        nullable=False,
        default=list
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )