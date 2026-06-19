"""Tests for product endpoints."""


class TestGetProducts:
    def test_get_products_empty(self, client):
        response = client.get("/products")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_products_with_data(self, client, sample_product):
        response = client.get("/products")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    def test_get_products_filter_by_category(self, client, sample_product, sample_category):
        cat_id = sample_category["id"]
        response = client.get(f"/products?category_id={cat_id}")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        for product in data:
            assert product["category_id"] == cat_id

    def test_get_products_filter_nonexistent_category(self, client, sample_product):
        response = client.get("/products?category_id=99999")
        assert response.status_code == 200
        assert response.json() == []


class TestGetProduct:
    def test_get_product_success(self, client, sample_product):
        pid = sample_product["id"]
        response = client.get(f"/products/{pid}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == pid
        assert data["name"] == "Test Product"
        assert "price" in data
        assert "created_at" in data

    def test_get_product_not_found(self, client):
        response = client.get("/products/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestCreateProduct:
    def test_create_product_success(self, client, sample_category):
        data = {
            "name": "New Dagger",
            "description": "Sharp and shiny",
            "price": 599.99,
            "material": "Damascus Steel",
            "image_url": "assets/images/products/new-dagger.jpg",
            "category_id": sample_category["id"],
        }
        response = client.post("/products", json=data)
        assert response.status_code == 201
        result = response.json()
        assert result["name"] == "New Dagger"
        assert result["price"] == 599.99

    def test_create_product_negative_price(self, client, sample_category):
        data = {
            "name": "Bad Product",
            "price": -1,
            "image_url": "img.jpg",
            "category_id": sample_category["id"],
        }
        response = client.post("/products", json=data)
        assert response.status_code == 400

    def test_create_product_nonexistent_category(self, client):
        data = {
            "name": "Orphan Product",
            "price": 100.00,
            "image_url": "img.jpg",
            "category_id": 99999,
        }
        response = client.post("/products", json=data)
        assert response.status_code == 400
        assert "does not exist" in response.json()["detail"].lower()

    def test_create_product_name_too_short(self, client, sample_category):
        data = {
            "name": "AB",
            "price": 100.00,
            "image_url": "img.jpg",
            "category_id": sample_category["id"],
        }
        response = client.post("/products", json=data)
        assert response.status_code == 400

    def test_create_product_missing_required_fields(self, client):
        response = client.post("/products", json={"name": "Incomplete"})
        assert response.status_code == 400


class TestUpdateProduct:
    def test_update_product_success(self, client, sample_product):
        pid = sample_product["id"]
        response = client.put(f"/products/{pid}", json={"name": "Updated Name"})
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"

    def test_update_product_not_found(self, client):
        response = client.put("/products/99999", json={"name": "Ghost"})
        assert response.status_code == 404


class TestDeleteProduct:
    def test_delete_product_success(self, client, sample_product):
        pid = sample_product["id"]
        response = client.delete(f"/products/{pid}")
        assert response.status_code == 204

    def test_delete_product_not_found(self, client):
        response = client.delete("/products/99999")
        assert response.status_code == 404

    def test_delete_product_verify_gone(self, client, sample_product):
        pid = sample_product["id"]
        client.delete(f"/products/{pid}")
        response = client.get(f"/products/{pid}")
        assert response.status_code == 404
