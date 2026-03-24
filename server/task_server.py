import grpc
import uuid
import time
from concurrent import futures
from generated import task_pb2, task_pb2_grpc

# In-memory хранилище
tasks_db = {}
# Очередь для WatchTasks — список подписчиков
watchers = []


class TaskServiceServicer(task_pb2_grpc.TaskServiceServicer):

    # ===== UNARY =====

    def CreateTask(self, request, context):
        if not request.title:
            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                "title is required"
            )

        task_id = str(uuid.uuid4())
        task = task_pb2.Task(
            id=task_id,
            title=request.title,
            description=request.description,
            assignee=request.assignee,
            status=task_pb2.PENDING,
        )
        tasks_db[task_id] = task

        # уведомляем всех подписчиков WatchTasks
        for watcher in watchers:
            watcher.append(task)

        return task

    def GetTask(self, request, context):
        if not request.id:
            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                "id is required"
            )

        task = tasks_db.get(request.id)
        if not task:
            context.abort(
                grpc.StatusCode.NOT_FOUND,
                f"task {request.id} not found"
            )

        return task

    def DeleteTask(self, request, context):
        if request.id not in tasks_db:
            context.abort(
                grpc.StatusCode.NOT_FOUND,
                f"task {request.id} not found"
            )

        del tasks_db[request.id]
        return task_pb2.DeleteTaskResponse(
            success=True,
            message=f"task {request.id} deleted"
        )

    # ===== SERVER STREAMING =====

    def WatchTasks(self, request, context):
        # регистрируем подписчика
        my_queue = []
        watchers.append(my_queue)

        try:
            # сначала шлём все существующие задачи
            for task in tasks_db.values():
                if not request.assignee or task.assignee == request.assignee:
                    yield task

            # потом ждём новые
            while context.is_active():
                if my_queue:
                    task = my_queue.pop(0)
                    if not request.assignee or task.assignee == request.assignee:
                        yield task
                else:
                    time.sleep(0.1)
        finally:
            watchers.remove(my_queue)

    # ===== CLIENT STREAMING =====

    def BulkCreateTasks(self, request_iterator, context):
        created_ids = []

        for request in request_iterator:
            if not request.title:
                continue  # пропускаем невалидные

            task_id = str(uuid.uuid4())
            task = task_pb2.Task(
                id=task_id,
                title=request.title,
                description=request.description,
                assignee=request.assignee,
                status=task_pb2.PENDING,
            )
            tasks_db[task_id] = task
            created_ids.append(task_id)

        return task_pb2.BulkCreateResponse(
            created_count=len(created_ids),
            task_ids=created_ids,
        )

    # ===== BIDIRECTIONAL STREAMING =====

    def TaskChat(self, request_iterator, context):
        for message in request_iterator:
            if message.task_id not in tasks_db:
                context.abort(
                    grpc.StatusCode.NOT_FOUND,
                    f"task {message.task_id} not found"
                )

            # эхо с подтверждением
            yield task_pb2.ChatMessage(
                task_id=message.task_id,
                user="server",
                text=f"[{message.user}]: {message.text}"
            )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    task_pb2_grpc.add_TaskServiceServicer_to_server(
        TaskServiceServicer(), server
    )
    server.add_insecure_port("[::]:50051")
    server.start()
    print("Server started on port 50051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
