import logging
import json
import queue
import threading
import time
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import (
    FileResponse,
    StreamingResponse,
    Response
)
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agents.pipeline import run_pipeline
from agents.llm import LLMUnavailableError
from tools.streetview import get_streetview_image


app = FastAPI(title="Unlisted")

STATIC = Path(__file__).parent / "static"

app.mount(
    "/static",
    StaticFiles(directory=STATIC),
    name="static"
)


class InvestigationRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.get("/how-it-works")
def how_it_works():
    return FileResponse(STATIC / "how-it-works.html")


@app.get("/data-sources")
def data_sources():
    return FileResponse(STATIC / "data-sources.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/streetview")
def streetview(
    latitude: float = Query(ge=40.49, le=40.92),
    longitude: float = Query(ge=-74.27, le=-73.65)
):
    image = get_streetview_image(latitude, longitude)

    if image is None:
        return Response(status_code=404)

    return Response(
        content=image,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store"}
    )


@app.post("/api/investigate")
def investigate(request: InvestigationRequest):
    events = queue.Queue()
    deadline = time.monotonic() + 240

    def emit(event):
        events.put(("progress", event))

    def worker():
        try:
            result = run_pipeline(
                request.question,
                on_event=emit
            )

            events.put(("result", result))

        except LLMUnavailableError:
            logging.getLogger(__name__).warning("AI research service temporarily unavailable")
            events.put(("error", {"message": "The AI research service is temporarily unavailable. Please try again shortly."}))

        except Exception:
            logging.getLogger(__name__).exception("Investigation worker failed")
            events.put((
                "error",
                {
                    "message": (
                        "Investigation failed. "
                        "Please try again."
                    )
                }
            ))

        finally:
            events.put(None)

    def stream():
        threading.Thread(
            target=worker,
            daemon=True
        ).start()

        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                yield 'event: error\ndata: {"message":"Investigation timed out. Try a narrower question."}\n\n'
                break
            try:
                item = events.get(timeout=min(10, remaining))

            except queue.Empty:
                yield ": heartbeat\n\n"
                continue

            if item is None:
                break

            kind, payload = item

            yield (
                f"event: {kind}\n"
                f"data: {json.dumps(payload, default=str)}\n\n"
            )

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )