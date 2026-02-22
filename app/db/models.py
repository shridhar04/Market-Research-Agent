import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped,mapped_column

from app.db.session import Base


class ResearchReport(Base):
    __tablename__ = "Research_Reports"

    id:Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    objective: Mapped[str] = mapped_column(String, nullable=False)
    region: Mapped[str] = mapped_column(String(100), nullable=False)
    market: Mapped[str] = mapped_column(String(100), nullable=False)
    report_markdown: Mapped[str] = mapped_column(String, nullable=False)
    summary_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

