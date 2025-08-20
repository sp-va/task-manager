from uuid import UUID
import typing as t

from sqlalchemy import delete, update, select, desc, distinct, insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.tasks import TaskModel


class TaskRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_tasks(
        self,
        task_id: t.Optional[UUID] = None,
        name: t.Optional[str] = None,
        description: t.Optional[str] = None,
    ) -> t.List[TaskModel]:
        query = select(TaskModel)

        if task_id:
            query = query.where(TaskModel.id == task_id)

        elif name:
            query = query.where(TaskModel.name.ilike(f"%{name}%"))

        elif description:
            query = query.where(TaskModel.description.ilike(f"%{description}%"))

        return (await self.db.execute(query)).scalars().all()

    async def add_task(
        self,
        task: TaskModel
    ) -> t.Union[TaskModel, Exception]:
        try:
            self.db.add(task)
            await self.db.commit()
            await self.db.refresh(task)
            return task
        except Exception as ex:
            await self.db.rollback()
            return ex

    async def delete_task(
            self,
            task_id: UUID
    ) -> None:
        query = delete(TaskModel).where(TaskModel.id == task_id)
        await self.db.execute(query)
        await self.db.commit()

    async def update_task_status(
            self,
            task_id: UUID,
            new_status: str,
    ) -> bool:
        task = (await self.db.execute(select(TaskModel).where(TaskModel.id == task_id))).scalar_one_or_none()

        if task is None:
            return False

        task.status = new_status
        await self.db.commit()
        return True
