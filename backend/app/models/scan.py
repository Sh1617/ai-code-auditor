import uuid

from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    JSON,
    ForeignKey
)
from sqlalchemy.sql import func

from app.database.database import Base


class Scan(Base):
    __tablename__ = "scans"

    scan_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        index=True
    )

    repository_id = Column(
        String(36),
        ForeignKey("repositories.repository_id"),
        nullable=False,
        index=True
    )

    scan_type = Column(
        String(50),
        nullable=False,
        default="full"
    )

    status = Column(
        String(30),
        nullable=False,
        default="completed"
    )

    total_findings = Column(
        Integer,
        nullable=False,
        default=0
    )

    severity_summary = Column(
        JSON,
        nullable=False,
        default=dict
    )

    results = Column(
        JSON,
        nullable=False,
        default=dict
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )