# test_todo_list.py
import pytest

from todo_list import Todo, TodoList


@pytest.fixture
def todo_list():
    """Fixture: 提供TodoList实例"""
    return TodoList()


class TestTodo:
    def test_init_default_not_completed(self):
        task = Todo("Buy milk")
        assert task.name == "Buy milk"
        assert task.completed is False

    def test_init_with_completed_true(self):
        task = Todo("Exercise", completed=True)
        assert task.completed is True

    def test_mark_completed(self):
        task = Todo("Read book")
        task.mark_completed()
        assert task.completed is True

    def test_str_pending(self):
        task = Todo("Homework")
        assert str(task) == "Homework - Pending"

    def test_str_completed(self):
        task = Todo("Homework", completed=True)
        assert str(task) == "Homework - Completed"


class TestTodoList:
    def test_init_empty(self, todo_list):
        assert todo_list.todos == []

    def test_add_task_success(self, todo_list):
        todo_list.add_task("Buy groceries")
        assert len(todo_list.todos) == 1
        assert todo_list.todos[0].name == "Buy groceries"
        assert todo_list.todos[0].completed is False

    def test_add_task_empty_name_raises(self, todo_list):
        with pytest.raises(ValueError, match="Task name cannot be empty"):
            todo_list.add_task("")

    def test_remove_task_success(self, todo_list):
        todo_list.add_task("Task A")
        todo_list.add_task("Task B")
        todo_list.remove_task("Task A")
        assert len(todo_list.todos) == 1
        assert todo_list.todos[0].name == "Task B"

    def test_remove_task_not_found_raises(self, todo_list):
        todo_list.add_task("Task A")
        with pytest.raises(ValueError, match="Task with name 'Missing' not found"):
            todo_list.remove_task("Missing")

    def test_remove_task_from_empty_list_raises(self, todo_list):
        with pytest.raises(ValueError, match="Task with name 'Task A' not found"):
            todo_list.remove_task("Task A")

    def test_mark_task_completed_success(self, todo_list):
        todo_list.add_task("Task A")
        todo_list.mark_task_completed("Task A")
        assert todo_list.todos[0].completed is True

    def test_mark_task_completed_not_found_raises(self, todo_list):
        with pytest.raises(ValueError, match="Task with name 'Missing' not found"):
            todo_list.mark_task_completed("Missing")

    def test_get_all_tasks_empty(self, todo_list):
        assert todo_list.get_all_tasks() == []

    def test_get_all_tasks_with_pending_and_completed(self, todo_list):
        todo_list.add_task("Task A")
        todo_list.add_task("Task B")
        todo_list.mark_task_completed("Task A")
        assert todo_list.get_all_tasks() == [
            "Task A - Completed",
            "Task B - Pending",
        ]
