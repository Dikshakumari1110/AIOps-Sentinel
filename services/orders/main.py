import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from common.logging_setup import get_logger
from orders.db import get_conn, init_db

logger = get_logger("orders")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the service starts.
    init_db()
    logger.info("database ready")
    yield


app = FastAPI(title="Orders service", lifespan=lifespan)


class OrderIn(BaseModel):
    item: str
    quantity: int = Field(gt=0)


def ms_since(start: float) -> float:
    return round((time.perf_counter() - start) * 1000, 2)


@app.middleware("http")
async def log_every_request(request: Request, call_next):
    # Skip health checks, otherwise they flood the logs every 10 seconds.
    if request.url.path == "/health":
        return await call_next(request)

    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    start = time.perf_counter()
    fields = {"request_id": request_id, "method": request.method, "path": request.url.path}
    try:
        response = await call_next(request)
    except Exception:
        fields["status"] = 500
        fields["duration_ms"] = ms_since(start)
        logger.exception("request failed", extra={"fields": fields})
        raise
    fields["status"] = response.status_code
    fields["duration_ms"] = ms_since(start)
    logger.info("request finished", extra={"fields": fields})
    response.headers["x-request-id"] = request_id
    return response


@app.get("/health")
def health():
    return {"status": "ok", "service": "orders"}


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    order_id = uuid.uuid4()
    start = time.perf_counter()
    with get_conn() as conn:
        row = conn.execute(
            "INSERT INTO orders (id, item, quantity, status) "
            "VALUES (%s, %s, %s, 'created') "
            "RETURNING id, item, quantity, status",
            (order_id, order.item, order.quantity),
        ).fetchone()
    logger.info(
        "order created",
        extra={"fields": {
            "order_id": str(order_id),
            "item": order.item,
            "quantity": order.quantity,
            "db_ms": ms_since(start),
        }},
    )
    return row


@app.get("/orders/{order_id}")
def get_order(order_id: uuid.UUID):
    start = time.perf_counter()
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, item, quantity, status FROM orders WHERE id = %s",
            (order_id,),
        ).fetchone()
    if row is None:
        logger.warning(
            "order not found",
            extra={"fields": {"order_id": str(order_id), "db_ms": ms_since(start)}},
        )
        raise HTTPException(status_code=404, detail="order not found")
    return row