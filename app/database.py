from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Text, Integer, DateTime, Boolean
from typing import Optional

from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=True)
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class BusinessSceneTemplate(Base):
    __tablename__ = "business_scene_template"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    l1_monitor_scene: Mapped[str] = mapped_column(String(100), nullable=False)
    l2_follow_up_way: Mapped[str] = mapped_column(String(100), nullable=False)
    l3_extension_definition: Mapped[str] = mapped_column(String(100), nullable=False)
    l4_extension_definition: Mapped[str] = mapped_column(String(100), nullable=False)
    follow_up_rule_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_template_text_style: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_temlate_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    optional_feedback_method: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_setting_frequency: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_setting_person: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_setting_method: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    creation_date: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.utcnow)
    last_update_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    last_update_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncSession:
    async with async_session_maker() as session:
        yield session
