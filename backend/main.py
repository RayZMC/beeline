from fastapi import FastAPI


app = FastAPI(title="Beeline API")


@app.get("/api/health")
def get_health() -> dict[str, str]:
    return {"status": "ok"}
