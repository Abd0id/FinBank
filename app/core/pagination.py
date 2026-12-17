import math
from typing import Generic, TypeVar
from pydantic import BaseModel

ItemType = TypeVar("ItemType")


# standard paginated response format across the api
class PaginatedResponse(BaseModel, Generic[ItemType]):
    items: list[ItemType]
    total: int
    page: int
    size: int
    pages: int


# builds the paginated response object from items and total count
def build_paginated_response(
    items: list[ItemType],
    total: int,
    page: int,
    size: int,
) -> PaginatedResponse[ItemType]:
    total_pages = math.ceil(total / size) if total > 0 else 0
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=total_pages,
    )
