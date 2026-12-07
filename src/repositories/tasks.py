from src.models.task import Task
from typing import Dict, List, Literal
from src.repositories.pagination import Pagination, PaginatedData
from sqlalchemy import select, desc, asc

class TaskNotFoundException(Exception):

    def __init__(self, task_id: int):
        self.message = f"Task with id '{task_id}' not found"
        super().__init__(self, self.message)

class TaskSortOnFieldNotAllowedException(Exception):

    def __init__(self, field: str):
        self.message = f"Task sort on field '{field}' not allowed"
        super().__init__(self, self.message)

class TaskFilterAndSorting:
    """Task filter"""

    search_string: str | None = None
    sort_by: Dict[str, Literal['asc', 'desc']] | None = None

    def __init__(self, search_string: str | None = None, sort_by: Dict[str, Literal['asc', 'desc']] = None):
        self.search_string = search_string
        self.sort_by = sort_by

    def get_sort_by(self) -> Dict[str, Literal['asc', 'desc']]:
        self.__validate_sort()

        if self.sort_by is None:
            self.sort_by = {}

        # Add a sort on id for consistent results
        if 'id' not in self.sort_by:
            self.sort_by['id'] = 'asc'

        return self.sort_by

    def __validate_sort(self) -> bool:
        """Validate sort field by checking if the user tries to sort on fields we don't allow sorting on"""

        allowed_fields = ['id', 'name', 'deadline']

        if self.sort_by is not None:
            for field in self.sort_by.keys():
                if field not in allowed_fields:
                    raise TaskSortOnFieldNotAllowedException(field)

        return True

class TaskRepository:
    """Task repository.
    This class handles all communication with the database for creating, updating, listing and deleting tasks"""

    def __init__(self, session_factory):
        self.session_factory = session_factory

    def paginate(self, pagination: Pagination | None, sort_and_filter: TaskFilterAndSorting | None = None) -> PaginatedData[Task]:
        """
        List all tasks, paginated

        :raises TaskSortOnFieldNotAllowedException if sorting is applied to an unsupported field
        """

        pagination = pagination or Pagination()
        with self.session_factory() as session:
            data = PaginatedData(page=pagination.page, page_size=pagination.page_size)\
                    .fill(session, self.__list_query(sort_and_filter))

        return data


    def list(self, sort_and_filter: TaskFilterAndSorting | None = None) -> List[Task]:
        """
        List all tasks

        :raises TaskSortOnFieldNotAllowedException if sorting is applied to an unsupported field
        """

        with self.session_factory() as session:
            tasks = list(session.scalars(self.__list_query(sort_and_filter)).all())

        return tasks

    def get(self, task_id: int) -> Task:
        """
        Get a task by its id

        :raises TaskNotFoundException if task not found
        """

        with self.session_factory() as session:
            task = session.query(Task).filter(Task.id == task_id).first()

        if task is None:
            raise TaskNotFoundException(task_id)

        return task

    def delete(self, task_id: int) -> None:
        """
        Delete a task

        :raises TaskNotFoundException if task not found
        """

        task = self.get(task_id)

        with self.session_factory() as session:
            session.delete(task)
            session.commit()

    def create(self, data: dict) -> Task:
        """Create a new task"""

        with self.session_factory() as session:
            task = Task(**data)
            session.add(task)
            session.commit()
            session.refresh(task)

        return task

    def update(self, task_id: int, update_fields: dict) -> Task:
        """
        Update a task

        :raises TaskNotFoundException if task not found
        """

        task = self.get(task_id)

        for key, value in update_fields.items():
            setattr(task, key, value)

        with self.session_factory() as session:
            session.add(task)
            session.commit()
            session.refresh(task)

        return task

    def __list_query(self, sort_and_filter: TaskFilterAndSorting | None = None):
        """
        Build the list query with filtering and sorting

        :raises TaskSortOnFieldNotAllowedException if sorting is applied to an unsupported field
        """

        sort_and_filter = sort_and_filter or TaskFilterAndSorting()
        stmt = select(Task)

        # Add filter clauses, currently only one
        if sort_and_filter.search_string:
            stmt = stmt.where(Task.name.ilike(f'%{sort_and_filter.search_string}%'))

        # Add sort by clauses
        for field, direction in sort_and_filter.get_sort_by().items():
            column = getattr(Task, field)
            stmt = stmt.order_by(desc(column) if direction == 'desc' else asc(column))

        return stmt