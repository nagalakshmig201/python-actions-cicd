from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="Python Actions CI/CD")
Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Hello from Python Actions CI/CD"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/version")
def read_version() -> dict[str, str]:
    return {"version": "1.0.0"}