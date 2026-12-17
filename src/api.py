"""FastAPI application for the LLM inference service."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .config import MODEL_NAME
from .metrics import get_metrics, record_latency, record_request
from .model import load_model
from .service import generate_response

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the model once when the application starts."""
    load_model()
    yield


app = FastAPI(title="LLMOps Assignment 3", lifespan=lifespan)


class PredictionRequest(BaseModel):
    """Request body for model inference."""

    text: str = Field(..., min_length=1)


@app.get("/health")
def health():
    """Report that the service is up, for load balancers and probes."""
    return {"status": "ok", "model": MODEL_NAME}


@app.post("/predict")
def predict(request: PredictionRequest):
    """Run inference on the request text and return the service response."""
    record_request()
    started = time.perf_counter()
    try:
        return generate_response(request.text)
    except (ValueError, TypeError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        # The caller gets a stable message; the detail stays in the logs.
        logger.exception("inference failed")
        raise HTTPException(status_code=500, detail="inference failed") from error
    finally:
        record_latency(time.perf_counter() - started)


@app.get("/metrics")
def metrics():
    """Expose request count and average latency."""
    return get_metrics()
