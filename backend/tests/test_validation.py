"""Tests for validation rules across all endpoints."""


class TestProductValidation:
    def _base_product(self, category_id):
        return {
            "name": "Valid Product",
            "price": 299.99,
            "image_url": "assets/images/test.jpg",
            "category_id": category_id,
        }

    def test_price_min_boundary(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["price"] = 0.01
        response = client.post("/products", json=data)
        assert response.status_code == 201

    def test_price_below_min(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["price"] = 0.00
        response = client.post("/products", json=data)
        assert response.status_code == 400

    def test_price_max_boundary(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["price"] = 999999.99
        response = client.post("/products", json=data)
        assert response.status_code == 201

    def test_price_above_max(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["price"] = 1000000.00
        response = client.post("/products", json=data)
        assert response.status_code == 400

    def test_name_min_length_boundary(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["name"] = "ABC"  # exactly 3 chars
        response = client.post("/products", json=data)
        assert response.status_code == 201

    def test_name_below_min_length(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["name"] = "AB"  # 2 chars
        response = client.post("/products", json=data)
        assert response.status_code == 400

    def test_name_max_length(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["name"] = "A" * 200  # exactly 200
        response = client.post("/products", json=data)
        assert response.status_code == 201

    def test_name_above_max_length(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["name"] = "A" * 201
        response = client.post("/products", json=data)
        assert response.status_code == 400

    def test_description_max_length(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["description"] = "A" * 1000  # exactly 1000
        response = client.post("/products", json=data)
        assert response.status_code == 201

    def test_description_above_max_length(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["description"] = "A" * 1001
        response = client.post("/products", json=data)
        assert response.status_code == 400

    def test_material_max_length(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["material"] = "A" * 50  # exactly 50
        response = client.post("/products", json=data)
        assert response.status_code == 201

    def test_material_above_max_length(self, client, sample_category):
        data = self._base_product(sample_category["id"])
        data["material"] = "A" * 51
        response = client.post("/products", json=data)
        assert response.status_code == 400


class TestInventoryValidation:
    def test_quantity_zero_allowed(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": 0})
        assert response.status_code == 200

    def test_quantity_max_allowed(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": 9999})
        assert response.status_code == 200

    def test_quantity_negative_rejected(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": -1})
        assert response.status_code == 400

    def test_quantity_above_max_rejected(self, client, sample_product_with_inventory):
        pid = sample_product_with_inventory["id"]
        response = client.put(f"/inventory/{pid}", json={"quantity_available": 10000})
        assert response.status_code == 400


class TestCheckoutValidation:
    def test_name_letters_and_spaces_valid(self, client):
        payload = {
            "customer_name": "John William Smith",
            "customer_email": "john@test.com",
            "items": [{"product_id": 1, "quantity": 1}],
        }
        response = client.post("/checkout", json=payload)
        assert response.status_code == 200

    def test_name_min_length_valid(self, client):
        payload = {
            "customer_name": "Jo",
            "customer_email": "jo@test.com",
            "items": [{"product_id": 1, "quantity": 1}],
        }
        response = client.post("/checkout", json=payload)
        assert response.status_code == 200

    def test_cart_item_quantity_min_valid(self, client):
        payload = {
            "customer_name": "John",
            "customer_email": "john@test.com",
            "items": [{"product_id": 1, "quantity": 1}],
        }
        response = client.post("/checkout", json=payload)
        assert response.status_code == 200

    def test_cart_item_quantity_max_valid(self, client):
        payload = {
            "customer_name": "John",
            "customer_email": "john@test.com",
            "items": [{"product_id": 1, "quantity": 99}],
        }
        response = client.post("/checkout", json=payload)
        assert response.status_code == 200


class TestErrorResponseFormat:
    def test_400_has_detail_key(self, client, sample_category):
        data = {
            "name": "AB",
            "price": 100.00,
            "image_url": "img.jpg",
            "category_id": sample_category["id"],
        }
        response = client.post("/products", json=data)
        assert response.status_code == 400
        assert "detail" in response.json()

    def test_404_has_detail_key(self, client):
        response = client.get("/products/99999")
        assert response.status_code == 404
        assert "detail" in response.json()
