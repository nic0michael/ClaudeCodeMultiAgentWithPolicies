"""Tests for inventory endpoints."""


class TestGetInventory:
    def test_get_inventory_success(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.get(f"/inventory/{pid}")
        assert response.status_code == 200
        data = response.json()
        assert data["product_id"] == pid
        assert data["quantity_available"] == 25
        assert "last_updated" in data

    def test_get_inventory_not_found(self, client):
        response = client.get("/inventory/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestUpdateInventory:
    def test_update_inventory_success(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": 50})
        assert response.status_code == 200
        assert response.json()["quantity_available"] == 50

    def test_update_inventory_zero(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": 0})
        assert response.status_code == 200
        assert response.json()["quantity_available"] == 0

    def test_update_inventory_max(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": 9999})
        assert response.status_code == 200
        assert response.json()["quantity_available"] == 9999

    def test_update_inventory_negative(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": -1})
        assert response.status_code == 400

    def test_update_inventory_over_max(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": 10000})
        assert response.status_code == 400

    def test_update_inventory_not_found(self, client):
        response = client.put("/inventory/99999", json={"quantity_available": 10})
        assert response.status_code == 404
