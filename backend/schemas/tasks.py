from uuid import UUID

from pydantic import BaseModel


class CreateTaskSchema(BaseModel):
    name: str
    description: str


class GetTaskSchema(CreateTaskSchema):
    id: UUID
    status: str
