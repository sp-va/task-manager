import typing as t
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from schemas.tasks import CreateTaskSchema
from models.tasks import TaskModel
from repositories.tasks import TaskRepository


class TaskService:
    def __init__(self, db: AsyncSession):
        self.repo = TaskRepository(db)

    async def get_task_by_id(
            self,
            task_id: UUID
    ) -> t.Optional[TaskModel]:
        result = await self.repo.get_tasks(task_id)

        if len(result) == 0:
            return None
        else:
            return result[0]

    async def search_tasks(
            self,
            name: t.Optional[str] = None,
            description: t.Optional[str] = None,
    ) -> t.Optional[t.List[TaskModel]]:
        result = await self.repo.get_tasks(
            name=name,
            description=description
        )

        if len(result) == 0:
            return None
        else:
            return result

    async def add_task(
            self,
            task_schema: CreateTaskSchema
    ) -> t.Union[UUID, Exception]:
        result = await self.repo.add_task(
            TaskModel(
                name=task_schema.name,
                description=task_schema.description,
                status="created"
            )
        )

        if isinstance(result, TaskModel):
            return result.id
        else:
            return result

    async def delete_task(
            self,
            task_id: UUID
    ) -> None:
        await self.repo.delete_task(task_id)

    async def update_task_status(
            self,
            task_id: UUID,
            new_status: str
    ) -> bool:
        return await self.repo.update_task_status(
            task_id,
            new_status
        )
