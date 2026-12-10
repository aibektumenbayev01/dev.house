from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    Response,
    status,
)

from app.deps import Pagination, get_pagination, get_store
from app.schemas import (
    ErrorResponse,
    TaskCreate,
    TaskPage,
    TaskRead,
    TaskUpdate,
)
from app.storage import TaskStore


router = APIRouter(
    prefix="/tasks",
    tags=["Задачи"],
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Задача не найдена",
        },
        422: {
            "model": ErrorResponse,
            "description": "Ошибка проверки данных",
        },
    },
)

StoreDependency = Annotated[TaskStore, Depends(get_store)]
PaginationDependency = Annotated[
    Pagination,
    Depends(get_pagination),
]
TaskId = Annotated[int, Path(ge=1)]


@router.post(
    "",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    data: TaskCreate,
    store: StoreDependency,
) -> TaskRead:
    return store.create(data)


@router.get("", response_model=TaskPage)
async def list_tasks(
    store: StoreDependency,
    pagination: PaginationDependency,
    done: Annotated[bool | None, Query()] = None,
    q: Annotated[str | None, Query(max_length=200)] = None,
) -> TaskPage:
    items, total = store.list_tasks(
        done=done,
        q=q,
        limit=pagination.limit,
        offset=pagination.offset,
    )

    return TaskPage(
        items=items,
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: TaskId,
    store: StoreDependency,
) -> TaskRead:
    task = store.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Задача не найдена",
        )

    return task


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: TaskId,
    data: TaskUpdate,
    store: StoreDependency,
) -> TaskRead:
    task = store.update(task_id, data)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Задача не найдена",
        )

    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_task(
    task_id: TaskId,
    store: StoreDependency,
) -> Response:
    deleted = store.delete(task_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Задача не найдена",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)