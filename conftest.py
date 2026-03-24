import pytest
import grpc
from generated import task_pb2_grpc


@pytest.fixture(scope="session")
def grpc_channel():
    channel = grpc.insecure_channel("localhost:50051")
    yield channel
    channel.close()


@pytest.fixture(scope="session")
def task_stub(grpc_channel):
    return task_pb2_grpc.TaskServiceStub(grpc_channel)
