"""Tests for checkout endpoint."""


class TestCheckout:
    def _valid_payload(self):
        return {
            "customer_name": "John Smith",
            "customer_email": "john@example.com",
            "items": [{"product_id": 1, "quantity": 2}],
        }

    def test_checkout_valid(self, client):
        response = client.post("/checkout", json=self._valid_payload())
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "order_id" in data
        assert data["message"] == "Order placed successfully"

    def test_checkout_invalid_email(self, client):
        payload = self._valid_payload()
        payload["customer_email"] = "notanemail"
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_name_with_numbers(self, client):
        payload = self._valid_payload()
        payload["customer_name"] = "John123"
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_name_too_short(self, client):
        payload = self._valid_payload()
        payload["customer_name"] = "J"
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_name_too_long(self, client):
        payload = self._valid_payload()
        payload["customer_name"] = "A" * 101
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_empty_cart(self, client):
        payload = self._valid_payload()
        payload["items"] = []
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_item_quantity_zero(self, client):
        payload = self._valid_payload()
        payload["items"] = [{"product_id": 1, "quantity": 0}]
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_item_quantity_over_max(self, client):
        payload = self._valid_payload()
        payload["items"] = [{"product_id": 1, "quantity": 100}]
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_missing_name(self, client):
        payload = {
            "customer_email": "john@example.com",
            "items": [{"product_id": 1, "quantity": 1}],
        }
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400

    def test_checkout_missing_email(self, client):
        payload = {
            "customer_name": "John Smith",
            "items": [{"product_id": 1, "quantity": 1}],
        }
        response = client.post("/checkout", json=payload)
        assert response.status_code == 400


class TestCheckoutResponseFormat:
    def test_response_has_detail_on_error(self, client):
        response = client.post("/checkout", json={"customer_name": "123", "customer_email": "bad", "items": []})
        assert response.status_code == 400
        assert response.headers["content-type"] == "application/json"
        assert "detail" in response.json()
