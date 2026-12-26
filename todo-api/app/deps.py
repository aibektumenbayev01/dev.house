from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, Query, Request

from app.config import Settings, get_settings
from app.storage import TaskStore


@dataclass
class Pagination:
    limit: int
    offset: int


def get_pagination(
    settings: Annotated[Settings, Depends(get_settings)],
    limit: Annotated[int | None, Query(ge=1)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Pagination:
    if limit is None:
        limit = min(20, settings.page_size_max)

    if limit > settings.page_size_max:
        raise HTTPException(
            status_code=422,
            detail=(
                "Параметр limit не должен превышать "
                f"{settings.page_size_max}"
            ),
        )

    return Pagination(limit=limit, offset=offset)


def get_store(request: Request) -> TaskStore:
    return request.app.state.task_store