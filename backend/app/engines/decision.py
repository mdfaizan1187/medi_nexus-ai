def build_decision_summary(forecast: dict, inventory: dict, expiry: list[dict], procurement: dict) -> dict:
    signals = []
    if inventory.get("stockout_risk") in {"critical", "high"}:
        signals.append({"type": "stockout", "priority": "high", "evidence": inventory})
    if any(x.get("risk_level") in {"critical", "high"} for x in expiry):
        signals.append({"type": "expiry", "priority": "high", "evidence": expiry})
    if procurement.get("recommended_order_quantity", 0) > 0:
        signals.append({"type": "procurement", "priority": "medium", "evidence": procurement})
    return {
        "signals": signals,
        "forecast": forecast,
        "inventory": inventory,
        "procurement": procurement,
        "explanation": "Recommendations are rule-based and grounded in the supplied inventory and demand inputs.",
    }
