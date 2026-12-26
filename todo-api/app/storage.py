from app.schemas import TaskCreate, TaskRead, TaskUpdate


class TaskStore:
    def __init__(self) -> None:
        self._tasks: dict[int, TaskRead] = {}
        self._next_id = 1

    def create(self, data: TaskCreate) -> TaskRead:
        task = TaskRead(
            id=self._next_id,
            title=data.title,
            done=data.done,
        )

        self._tasks[task.id] = task
        self._next_id += 1

        return task

    def list_tasks(
        self,
        *,
        done: bool | None,
        q: str | None,
        limit: int,
        offset: int,
    ) -> tuple[list[TaskRead], int]:
        tasks = sorted(
            self._tasks.values(),
            key=lambda task: task.id,
        )

        if done is not None:
            tasks = [
                task
                for task in tasks
                if task.done == done
            ]

        if q is not None:
            search = q.strip().casefold()

            tasks = [
                task
                for task in tasks
                if search in task.title.casefold()
            ]

        total = len(tasks)
        items = tasks[offset:offset + limit]

        return items, total

    def get(self, task_id: int) -> TaskRead | None:
        return self._tasks.get(task_id)

    def update(
        self,
        task_id: int,
        data: TaskUpdate,
    ) -> TaskRead | None:
        task = self.get(task_id)

        if task is None:
            return None

        changes = data.model_dump(exclude_unset=True)
        updated_task = task.model_copy(update=changes)

        self._tasks[task_id] = updated_task

        return updated_task

    def delete(self, task_id: int) -> bool:
        task = self._tasks.pop(task_id, None)
        return task is not None