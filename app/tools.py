
# app/tools.py

ORDERS = {
    "1042": {
        "order_id": "1042",
        "customer_name": "Sarah",
        "service": "Meal delivery",
        "status": "Out for delivery",
        "estimated_delivery": "12:30 PM",
    },
    "1043": {
        "order_id": "1043",
        "customer_name": "John",
        "service": "Laundry",
        "status": "Processing",
        "estimated_delivery": "Tomorrow, 10:00 AM",
    },
    "1044": {
        "order_id": "1044",
        "customer_name": "Mary",
        "service": "Meal delivery",
        "status": "Delivered",
        "estimated_delivery": "11:45 AM",
    },
}


def get_order_status(order_id: str) -> dict:
    """Retrieve the status of an order."""

    order = ORDERS.get(order_id)

    if order is None:
        return {
            "success": False,
            "error": "Order not found."
        }

    return {
        "success": True,
        "order": order
    }
