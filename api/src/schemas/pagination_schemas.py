from typing import TypeVar, Generic
from pydantic import BaseModel

T = TypeVar("T")

class PaginationResponse(BaseModel, Generic[T]):
    data: list[T]

    page: int
    limit: int
    total: int
    total_pages: int

    has_next: bool
    has_previous: bool