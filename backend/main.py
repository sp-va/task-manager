from fastapi import FastAPI

from api.v1.tasks_router import router as tasks_router


app = FastAPI(
    root_path="/api/v1",
)


app.include_router(tasks_router)
