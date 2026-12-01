"""Legacy SQLAlchemy project model retained for compatibility.

This repository's DatasetHub package does not require the legacy application's
SQLAlchemy/core modules. When those optional modules are installed, the original
Project model remains available; otherwise importing the repository package is
safe (including during pytest collection).
"""
try:
    import re
    from datetime import datetime
    from typing import TYPE_CHECKING, Optional, Union
    from unicodedata import normalize
    from uuid import UUID, uuid4

    from sqlalchemy import and_, delete, inspect, select
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy.orm import Mapped, mapped_column, relationship, selectinload
    from sqlalchemy.sql import func

    from core.db.models import Base
except ModuleNotFoundError as exc:
    if exc.name not in {"sqlalchemy", "core", "core.db", "core.db.models"}:
        raise
    __all__: list[str] = []
else:
    if TYPE_CHECKING:
        from core.db.models import Branch

    class Project(Base):
        __tablename__ = "projects"

        id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
        name: Mapped[str] = mapped_column()
        created_at: Mapped[datetime] = mapped_column(server_default=func.now())
        folder_name: Mapped[str] = mapped_column(
            default=lambda context: Project.get_folder_from_project_name(
                context.get_current_parameters()["name"]
            )
        )
        branches: Mapped[list["Branch"]] = relationship(
            back_populates="project", cascade="all", lazy="raise"
        )

        @staticmethod
        async def get_by_id(
            session: "AsyncSession", project_id: Union[str, UUID]
        ) -> Optional["Project"]:
            if not isinstance(project_id, UUID):
                project_id = UUID(project_id)
            result = await session.execute(
                select(Project).where(Project.id == project_id)
            )
            return result.scalar_one_or_none()

        async def get_branch(self, name: Optional[str] = None) -> Optional["Branch"]:
            from core.db.models import Branch

            session = inspect(self).async_session
            if session is None:
                raise ValueError("Project instance not associated with a DB session.")
            if name is None:
                name = Branch.DEFAULT
            result = await session.execute(
                select(Branch).where(
                    Branch.project_id == self.id, Branch.name == name
                )
            )
            return result.scalar_one_or_none()

        @staticmethod
        async def get_all_projects(session: "AsyncSession") -> list["Project"]:
            from core.db.models import Branch, ProjectState

            latest_state_query = (
                select(
                    ProjectState.branch_id,
                    func.max(ProjectState.step_index).label("max_index"),
                )
                .group_by(ProjectState.branch_id)
                .subquery()
            )
            query = (
                select(Project, Branch, ProjectState)
                .join(Branch, Project.branches)
                .join(ProjectState, Branch.states)
                .join(
                    latest_state_query,
                    and_(
                        ProjectState.branch_id == latest_state_query.columns.branch_id,
                        ProjectState.step_index == latest_state_query.columns.max_index,
                    ),
                )
                .options(selectinload(Project.branches), selectinload(Branch.states))
                .order_by(Project.name, Branch.name)
            )
            results = await session.execute(query)
            return results.scalars().all()

        @staticmethod
        def get_folder_from_project_name(name: str) -> str:
            name = normalize("NFKD", name).encode("ascii", "ignore").decode("utf-8")
            return re.sub(r"[^a-zA-Z0-9]+", "-", name).lower().strip("-")

        @staticmethod
        async def delete_by_id(session: "AsyncSession", project_id: UUID) -> int:
            result = await session.execute(
                delete(Project).where(Project.id == project_id)
            )
            return result.rowcount
