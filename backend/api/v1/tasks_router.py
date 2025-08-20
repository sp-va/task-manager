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
