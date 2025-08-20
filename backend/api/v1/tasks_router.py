import typing as t
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import db_session
from services.tasks import TaskService
from schemas.tasks import CreateTaskSchema, GetTaskSchema


router = APIRouter(
    prefix="/tasks"
)


@router.get("/search")
async def search_tasks_endpoint(
    name: t.Optional[str] = None,
    description: t.Optional[str] = None,
    db: AsyncSession = Depends(db_session),
) -> t.List[GetTaskSchema]:
    """Поиск задач по названию или описанию

    Args:
        name (t.Optional[str], optional): Название задачи. Defaults to None.
        description (t.Optional[str], optional): Описание задачи. Defaults to None.

    Returns:
        t.List[GetTaskSchema]: Массив объектов задач
    """
    result = await TaskService(db).search_tasks(
        name=name,
        description=description
    )

    if result is None:
        return JSONResponse(
            None,
            status_code=status.HTTP_404_NOT_FOUND
        )
    else:
        return [
                GetTaskSchema(
                    name=t.name,
                    description=t.description,
                    id=t.id,
                    status=t.status
                ) for t in result
            ]


@router.get("/{task_id}")
async def get_task_by_id_endpoint(
    task_id: UUID,
    db: AsyncSession = Depends(db_session)
) -> GetTaskSchema:
    """Получить инфу о задаче по идентификатору

    Args:
        task_id (UUID): Идентификатор задачи

    Returns:
        GetTaskSchema: Объект задачи
    """
    result = await TaskService(db).get_task_by_id(
        task_id
    )

    if result is None:
        return JSONResponse(
            None,
            status_code=status.HTTP_404_NOT_FOUND
        )
    else:
        return GetTaskSchema(
                name=result.name,
                description=result.description,
                id=result.id,
                status=result.status
            )


@router.get("")
async def list_tasks_endpoint(
    db: AsyncSession = Depends(db_session),
) -> t.List[GetTaskSchema]:
    """Получить массив всех объектов задач

    Returns:
        t.List[GetTaskSchema]: массив объектов задач
    """
    result = await TaskService(db).search_tasks()

    if result is None:
        return JSONResponse(
            None,
            status_code=status.HTTP_404_NOT_FOUND
        )
    else:
        return [
                GetTaskSchema(
                    name=t.name,
                    description=t.description,
                    id=t.id,
                    status=t.status
                ) for t in result
            ]


@router.delete("/{task_id}")
async def delete_task_endpoint(
    task_id: UUID,
    db: AsyncSession = Depends(db_session),
) -> None:
    """Удалить задач по ее идентификатору

    Args:
        task_id (UUID): Идентификатор задачи

    Returns:
        _type_: нет тела ответа
    """
    await TaskService(db).delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{task_id}")
async def update_task_status(
    task_id: UUID,
    new_status: t.Literal[
        "in_progress",
        "completed"
    ],
    db: AsyncSession = Depends(db_session),
) -> t.Optional[t.Dict]:
    """Изменить статус задачи по ее идентификатору

    Args:
        task_id (UUID): идентификатор задачи
        new_status (t.Literal[ &quot;in_progress&quot;, &quot;completed&quot; ]):
        Новый статус задачи

    Returns:
        t.Optional[t.Dict]: Результат успеха, либо сообщение об ошибке
    """
    result = await TaskService(db).update_task_status(
        task_id,
        new_status
    )

    if result:
        return JSONResponse(
            {"result": "success"},
        )
    else:
        return JSONResponse(
            None,
            status_code=status.HTTP_404_NOT_FOUND
        )


@router.post("")
async def add_task_endpoint(
    create_task_schema: CreateTaskSchema,
    db: AsyncSession = Depends(db_session),
) -> t.Dict:
    """Добавить новую задачу

    Args:
        create_task_schema (CreateTaskSchema):
        объект, принимающий имя задачи и ее описание

    Returns:
        t.Dict: резльтат создания задачи
    """
    result = await TaskService(db).add_task(create_task_schema)

    if isinstance(result, UUID):
        return JSONResponse(
            {"result": f"task created with id {result}"}
        )
    if isinstance(result, Exception):
        return JSONResponse(
            {"result": f"error occured: {result.__str__}"},
            status_code=status.HTTP_400_BAD_REQUEST
        )
