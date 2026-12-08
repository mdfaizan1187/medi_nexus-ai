from datetime import date, timedelta
from app.engines.forecasting import moving_average, weighted_moving_average, inventory_metrics
from app.engines.expiry import classify_expiry, fefo_sort
from app.engines.procurement import calculate_procurement

def test_moving_average():
    assert moving_average([1, 2, 3], 3) == 2

def test_weighted_average():
    assert weighted_moving_average([1, 2, 3]) > 2

def test_inventory_metrics():
    result = inventory_metrics(10, 5, 2)
    assert result["days_to_stockout"] == 2
    assert result["reorder_point"] == 10

def test_expiry_classification():
    assert classify_expiry(date.today() + timedelta(days=10)) == "critical"

def test_fefo_sort():
    rows = [{"expiry_date": "2027-02-01"}, {"expiry_date": "2027-01-01"}]
    assert fefo_sort(rows)[0]["expiry_date"] == "2027-01-01"

def test_procurement():
    result = calculate_procurement(10, 0, 0, 2, 5)
    assert result["recommended_order_quantity"] >= 0
