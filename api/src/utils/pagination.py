from math import ceil
from typing import TypeVar

from src.schemas.pagination_schemas import PaginationResponse

T = TypeVar("T")

def build_pagination(
    data: list[T],
    total: int,
    page: int,
    limit: int
) -> PaginationResponse[T]:
    if page < 1 or limit < 1:
        raise ValueError("Page and limit must be positive")

    total_pages = ceil(total / limit)

    return PaginationResponse(
        data=data,
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_previous=page > 1 and total_pages > 0
    )

def paginate_list(
    data: list[T],
    page: int = 1,
    limit: int = 50
) -> PaginationResponse[T]:
    if page < 1 or limit < 1:
        raise ValueError("Page and limit must be positive")

    offset = (page - 1) * limit

    return build_pagination(
        data=data[offset:offset + limit],
        total=len(data),
        page=page,
        limit=limit
    )


async def paginate_collection(
    collection,
    filters: dict | None = None,
    projection: dict | None = None,
    sort: list | None = None,
    page: int = 1,
    limit: int = 50
):
    if page < 1 or limit < 1:
        raise ValueError("Page and limit must be positive")

    filters = filters or {}
    offset = (page - 1) * limit

    total = await collection.count_documents(filters)

    cursor = collection.find(filters, projection)

    cursor = cursor.sort(sort or [("_id", 1)])

    cursor = cursor.skip(offset).limit(limit)

    data = await cursor.to_list(length=limit)

    return build_pagination(
        data=data,
        total=total,
        page=page,
        limit=limit
    )

async def paginate_aggregation(
    collection,
    pipeline: list[dict],
    page: int = 1,
    limit: int = 50
):
    if page < 1 or limit < 1:
        raise ValueError("Invalid pagination parameters")

    offset = (page - 1) * limit

    paginated_pipeline = [
        *pipeline,
        {
            "$facet": {
                "data": [
                    {"$skip": offset},
                    {"$limit": limit}
                ],
                "metadata": [
                    {"$count": "total"}
                ]
            }
        }
    ]

    results = await collection.aggregate(
        paginated_pipeline
    ).to_list(length=1)

    result = results[0] if results else {}
    metadata = result.get("metadata", [])

    return build_pagination(
        data=result.get("data", []),
        total=metadata[0]["total"] if metadata else 0,
        page=page,
        limit=limit
    )