from fastapi import FastAPI
from dapr.clients import DaprClient
import uvicorn
import logging

logger = logging.getLogger(__name__)
app = FastAPI(title="code-review-service")


@app.get("/health")
def health():
    return {"status": "ok", "service": "code-review-service"}


@app.post("/events/{topic}")
async def handle_event(topic: str, data: dict):
    """Dapr pub/sub event handler."""
    logger.info(f"Received event on {topic}: {data}")
    # TODO: implement event handling logic
    return {"status": "received"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
