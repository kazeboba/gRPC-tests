import grpc
import pytest
from generated import task_pb2


class TestCreateTask:

    def test_create_task_success(self, task_stub):
        request = task_pb2.CreateTaskRequest(
            title="Fix bug #42",
            description="NullPointerException in UserService",
            assignee="alice"
        )
        response = task_stub.CreateTask(request)

        assert response.id != ""
        assert response.title == "Fix bug #42"
        assert response.assignee == "alice"
        assert response.status == task_pb2.PENDING

    def test_create_task_without_description(self, task_stub):
        request = task_pb2.CreateTaskRequest(
            title="Quick fix",
        )
        response = task_stub.CreateTask(request)

        assert response.id != ""
        assert response.description == ""

    def test_create_task_empty_title_returns_error(self, task_stub):
        request = task_pb2.CreateTaskRequest(title="")

        with pytest.raises(grpc.RpcError) as exc_info:
            task_stub.CreateTask(request)

        assert exc_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT


class TestGetTask:

    def test_get_existing_task(self, task_stub):
        # сначала создаём
        created = task_stub.CreateTask(
            task_pb2.CreateTaskRequest(title="Task to get")
        )

        # потом получаем
        response = task_stub.GetTask(
            task_pb2.GetTaskRequest(id=created.id)
        )

        assert response.id == created.id
        assert response.title == "Task to get"

    def test_get_nonexistent_task_returns_not_found(self, task_stub):
        with pytest.raises(grpc.RpcError) as exc_info:
            task_stub.GetTask(
                task_pb2.GetTaskRequest(id="nonexistent-id-xyz")
            )

        assert exc_info.value.code() == grpc.StatusCode.NOT_FOUND

    def test_get_task_empty_id_returns_error(self, task_stub):
        with pytest.raises(grpc.RpcError) as exc_info:
            task_stub.GetTask(task_pb2.GetTaskRequest(id=""))

        assert exc_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT


class TestDeleteTask:

    def test_delete_existing_task(self, task_stub):
        created = task_stub.CreateTask(
            task_pb2.CreateTaskRequest(title="Task to delete")
        )

        response = task_stub.DeleteTask(
            task_pb2.DeleteTaskRequest(id=created.id)
        )

        assert response.success is True

    def test_deleted_task_not_found_after_deletion(self, task_stub):
        created = task_stub.CreateTask(
            task_pb2.CreateTaskRequest(title="Task to delete and check")
        )
        task_stub.DeleteTask(
            task_pb2.DeleteTaskRequest(id=created.id)
        )

        # после удаления должен вернуть NOT_FOUND
        with pytest.raises(grpc.RpcError) as exc_info:
            task_stub.GetTask(task_pb2.GetTaskRequest(id=created.id))

        assert exc_info.value.code() == grpc.StatusCode.NOT_FOUND

    def test_delete_nonexistent_task_returns_not_found(self, task_stub):
        with pytest.raises(grpc.RpcError) as exc_info:
            task_stub.DeleteTask(
                task_pb2.DeleteTaskRequest(id="nonexistent-id-xyz")
            )

        assert exc_info.value.code() == grpc.StatusCode.NOT_FOUND