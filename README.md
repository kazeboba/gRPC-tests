# gRPC API Tests — Practice Project

A hands-on project for learning and practicing **gRPC service testing in Python** using `pytest`.  
Built from scratch — including the server, `.proto` contract, and test suite.

---

## 🧱 What's Inside

A fully functional **TaskManager** gRPC service with all 4 call types:

| Method | Type | Description |
|---|---|---|
| `CreateTask` | Unary | Create a new task |
| `GetTask` | Unary | Get task by ID |
| `DeleteTask` | Unary | Delete task by ID |
| `WatchTasks` | Server streaming | Subscribe to new tasks (with assignee filter) |
| `BulkCreateTasks` | Client streaming | Create multiple tasks in one stream |
| `TaskChat` | Bidirectional streaming | Live chat attached to a task |

---

## 🗂 Project Structure

```
grpc_practice/
├── proto/
│   └── task.proto            # Service contract
├── generated/                # Auto-generated gRPC stubs (from .proto)
│   ├── task_pb2.py
│   └── task_pb2_grpc.py
├── server/
│   └── task_server.py        # gRPC server implementation (in-memory)
├── tests/
│   ├── conftest.py           # Fixtures: channel, stub
│   └── test_tasks.py         # Test suite
├── generate_proto.sh         # Script to regenerate stubs
└── requirements.txt
```

---

## 🚀 Getting Started

**1. Clone the repo and create a virtual environment**
```bash
git clone https://github.com/your-username/grpc-api-tests.git
cd grpc-api-tests
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Generate gRPC stubs from .proto**
```bash
bash generate_proto.sh
```

**4. Start the server**
```bash
python -m server.task_server
# Server started on port 50051
```

**5. Run tests** (in a separate terminal)
```bash
pytest -v
```

---

## 🧪 What Is Tested

- ✅ Successful task creation with all fields
- ✅ Task creation with optional fields omitted
- ✅ Empty title returns `INVALID_ARGUMENT`
- ✅ Get existing task by ID
- ✅ Get non-existent task returns `NOT_FOUND`
- ✅ Delete task and verify it's gone
- ✅ Delete non-existent task returns `NOT_FOUND`
- ✅ gRPC status codes validation

---

## 🛠 Tech Stack

- **Python** 3.11
- **gRPC** / `grpcio` — transport protocol
- **protobuf** / `grpcio-tools` — contract definition and code generation
- **pytest** — test framework
- **In-memory storage** — no external dependencies, runs out of the box

---

## 📦 requirements.txt

```
grpcio
grpcio-tools
pytest
```

---

## 💡 Key Concepts Covered

- Writing a `.proto` file from scratch
- Generating Python stubs with `grpc_tools.protoc`
- All 4 gRPC call types: unary, server streaming, client streaming, bidirectional
- Testing happy path and error scenarios
- Validating gRPC status codes (`NOT_FOUND`, `INVALID_ARGUMENT`)
- pytest fixtures with `scope="session"` for channel reuse

---

## 🔜 What's Next

- [ ] Add tests for streaming methods
- [ ] Parallel test execution with `pytest-xdist`
- [ ] Auth via gRPC metadata (token passing)
- [ ] Dockerize the server
- [ ] CI with GitHub Actions

---

## 📚 Useful Resources

- [gRPC Python Quickstart](https://grpc.io/docs/languages/python/quickstart/)
- [pytest docs](https://docs.pytest.org/)
- [Habr — Testing gRPC in Python](https://habr.com/ru/articles/983292/)
