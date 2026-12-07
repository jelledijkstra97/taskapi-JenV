from typing import List, Self, Callable
from sqlalchemy import select, func

class Pagination:
    """Pagination class"""

    page: int = 1
    page_size: int = 10

    def __init__(self, page: int | None = None, page_size: int | None = None):
        self.page = page or 1
        self.page_size = page_size or 10

class PaginatedData[T]:
    """Paginated data class"""

    items: List[T]
    total_records: int
    page: int
    page_size: int

    def __init__(self, page: int, page_size: int):
        self.page = page
        self.page_size = page_size

    def fill(self, session, stmt) -> Self:
        self.total_records = session.scalar(
            select(func.count()).select_from(stmt.order_by(None).subquery())
        )
        self.items = list(session.scalars(
            stmt.limit(self.page_size).offset((self.page - 1) * self.page_size)
        ))

        return self

    def map_items[O](self, mapper: Callable[[T], O]) -> "PaginatedData[O]":
        mapped = PaginatedData(page=self.page, page_size=self.page_size)
        mapped.total_records = self.total_records
        mapped.items = [mapper(item) for item in self.items]

        return mapped