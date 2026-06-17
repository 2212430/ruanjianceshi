class Todo:
    def __init__(self, name, completed=False):
        self.name = name
        self.completed = completed

    def mark_completed(self):
        self.completed = True

    def __str__(self):
        return f"{self.name} - {'Completed' if self.completed else 'Pending'}"


class TodoList:
    def __init__(self):
        self.todos = []

    def add_task(self, name):
        if not name:
            raise ValueError("Task name cannot be empty")
        self.todos.append(Todo(name))

    def remove_task(self, name):
        task_to_remove = None
        for task in self.todos:
            if task.name == name:
                task_to_remove = task
                break
        if task_to_remove:
            self.todos.remove(task_to_remove)
        else:
            raise ValueError(f"Task with name '{name}' not found")

    def mark_task_completed(self, name):
        for task in self.todos:
            if task.name == name:
                task.mark_completed()
                return
        raise ValueError(f"Task with name '{name}' not found")

    def get_all_tasks(self):
        return [str(task) for task in self.todos]
