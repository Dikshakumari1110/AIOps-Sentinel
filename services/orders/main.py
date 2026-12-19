import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from common.logging_setup import get_logger

logger = get_logger("orders")
app = FastAPI(title="Orders service")

# Orders are kept in memory for now. We move them to PostgreSQL in the next step.
ORDERS: dict[str, dict] = {}


class OrderIn(BaseModel):
    item: str
    quantity: int = Field(gt=0)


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
        fields["duration_ms"] = round((time.perf_counter() - start) * 1000, 2)
        logger.exception("request failed", extra={"fields": fields})
        raise
    fields["status"] = response.status_code
    fields["duration_ms"] = round((time.perf_counter() - start) * 1000, 2)
    logger.info("request finished", extra={"fields": fields})
    response.headers["x-request-id"] = request_id
    return response


@app.get("/health")
def health():
    return {"status": "ok", "service": "orders"}


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    order_id = str(uuid.uuid4())
    ORDERS[order_id] = {
        "id": order_id,
        "item": order.item,
        "quantity": order.quantity,
        "status": "created",
    }
    logger.info(
        "order created",
        extra={"fields": {"order_id": order_id, "item": order.item, "quantity": order.quantity}},
    )
    return ORDERS[order_id]


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    order = ORDERS.get(order_id)
    if order is None:
        logger.warning("order not found", extra={"fields": {"order_id": order_id}})
        raise HTTPException(status_code=404, detail="order not found")
    return order