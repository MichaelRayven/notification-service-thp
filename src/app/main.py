from fastapi import FastAPI

app = FastAPI()


@app.get("/healthcheck", status_code=204)
async def healthcheck() -> None:
    return
