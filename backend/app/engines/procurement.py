import math

def calculate_procurement(on_hand: int, reserved: int, incoming: int, daily_demand: float,
                          lead_days: int, review_days: int = 7, safety_days: int = 3) -> dict:
    demand = max(0.0, daily_demand)
    inventory_position = max(0, on_hand) - max(0, reserved) + max(0, incoming)
    target = math.ceil(demand * max(0, lead_days + review_days + safety_days))
    reorder_point = math.ceil(demand * max(0, lead_days + safety_days))
    quantity = max(0, target - inventory_position)
    return {
        "inventory_position": inventory_position,
        "reorder_point": reorder_point,
        "target_stock": target,
        "recommended_order_quantity": quantity,
        "recommendation": "order" if inventory_position <= reorder_point and quantity > 0 else "monitor",
    }
