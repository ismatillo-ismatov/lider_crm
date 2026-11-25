import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

STATUS_MAP = {
    "accepted" : "CONFIRMED",
    "delivering" : "IN_TRANSIT",
    "delivered" : "DELIVERED",
    "returned" : "RETURNED",
    "canceled" : "CANCELLED",
}


def notify_basemarket_order_status(order):
    mapped_status = STATUS_MAP.get(order.status)
    if not mapped_status:
        return

    sku = getattr(order.product,"sku",None)
    if not sku:
        return

    payload = {
        "order_id" : f"LIDER-{order.id}",
        "sku" : sku,
        "quantity" : getattr(order,"quantity",1),
        "status" : mapped_status,
    }
    headers = {
        "X-Webhook-Secret" : settings.BASEMARKET_WEBHOOK_SECRET,
        "Content-Type": "application/json",
    }

    try:
        res = requests.post(
            settings.BASEMARKET_WEBHOOK_SECRET,
            json=payload,
            headers=headers,
            timeout=5,
        )
        raise res.raise_for_status()
    except requests.RequestException as exc:
        logger.error("BaseMarket webhook error for order %s: %s",order.id,exc)