"""Tests for category endpoints."""


class TestGetCategories:
    def test_get_categories_empty(self, client):
        response = client.get("/categories")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_categories_with_data(self, client, sample_category):
        response = client.get("/categories")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["name"] == "Test Category"


class TestCreateCategory:
    def test_create_category_success(self, client):
        response = client.post("/categories", json={"name": "Swords", "description": "Big blades"})
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Swords"
        assert data["description"] == "Big blades"
        assert "id" in data

    def test_create_category_name_only(self, client):
        response = client.post("/categories", json={"name": "Daggers"})
        assert response.status_code == 201
        assert response.json()["description"] is None

    def test_create_category_missing_name(self, client):
        response = client.post("/categories", json={"description": "No name"})
        assert response.status_code == 400


class TestUpdateCategory:
    def test_update_category_success(self, client, sample_category):
        cat_id = sample_category["id"]
        response = client.put(f"/categories/{cat_id}", json={"name": "Updated Name"})
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"

    def test_update_category_not_found(self, client):
        response = client.put("/categories/99999", json={"name": "Ghost"})
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestDeleteCategory:
    def test_delete_category_success(self, client, sample_category):
        cat_id = sample_category["id"]
        response = client.delete(f"/categories/{cat_id}")
        assert response.status_code == 204

    def test_delete_category_not_found(self, client):
        response = client.delete("/categories/99999")
        assert response.status_code == 404
