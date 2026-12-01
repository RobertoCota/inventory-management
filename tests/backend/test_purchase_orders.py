"""
Tests for the purchase order API endpoints.
"""
import pytest

import main


@pytest.fixture(autouse=True)
def reset_purchase_orders():
    """Purchase orders live in module-level memory, so restore them after each test."""
    original = list(main.purchase_orders)
    yield
    main.purchase_orders[:] = original


def make_request(backlog_item_id="1", **overrides):
    body = {
        "backlog_item_id": backlog_item_id,
        "supplier_name": "Acme Components",
        "quantity": 350,
        "unit_cost": 2.5,
        "expected_delivery_date": "2025-11-20",
        "notes": "Rush order",
    }
    body.update(overrides)
    return body


class TestPurchaseOrderEndpoints:
    """Test suite for purchase order endpoints."""

    def test_create_purchase_order(self, client):
        """Test creating a purchase order for a backlog item."""
        response = client.post("/api/purchase-orders", json=make_request())
        assert response.status_code == 201

        po = response.json()
        assert po["backlog_item_id"] == "1"
        assert po["supplier_name"] == "Acme Components"
        assert po["quantity"] == 350
        assert po["status"] == "pending"
        assert "id" in po
        assert "created_date" in po

    def test_get_purchase_order_by_backlog_item(self, client):
        """Test fetching a purchase order after creating it."""
        created = client.post("/api/purchase-orders", json=make_request()).json()

        response = client.get("/api/purchase-orders/1")
        assert response.status_code == 200
        assert response.json()["id"] == created["id"]

    def test_get_nonexistent_purchase_order(self, client):
        """Test fetching a purchase order for a backlog item without one."""
        response = client.get("/api/purchase-orders/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_create_for_nonexistent_backlog_item(self, client):
        """Test that a PO needs an existing backlog item."""
        response = client.post("/api/purchase-orders", json=make_request("nonexistent-999"))
        assert response.status_code == 404

    def test_create_duplicate_purchase_order(self, client):
        """Test that only one PO per backlog item is allowed."""
        client.post("/api/purchase-orders", json=make_request())
        response = client.post("/api/purchase-orders", json=make_request())
        assert response.status_code == 409

    @pytest.mark.parametrize("overrides", [{"quantity": 0}, {"quantity": -5}, {"unit_cost": -1}])
    def test_create_with_invalid_numbers(self, client, overrides):
        """Test rejection of non-positive quantity and negative unit cost."""
        response = client.post("/api/purchase-orders", json=make_request(**overrides))
        assert response.status_code == 400

    def test_create_missing_required_field(self, client):
        """Test validation when a required field is missing."""
        body = make_request()
        del body["supplier_name"]
        response = client.post("/api/purchase-orders", json=body)
        assert response.status_code == 422

    def test_backlog_reflects_purchase_order(self, client):
        """Test that /api/backlog exposes the PO so the UI shows View PO after reload."""
        po = client.post("/api/purchase-orders", json=make_request()).json()

        items = {item["id"]: item for item in client.get("/api/backlog").json()}
        assert items["1"]["has_purchase_order"] is True
        assert items["1"]["purchase_order_id"] == po["id"]
        assert items["2"]["has_purchase_order"] is False
        assert items["2"]["purchase_order_id"] is None
