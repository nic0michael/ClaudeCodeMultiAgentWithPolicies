"""
Seed script for the Damascus Dagger Shop database.
Idempotent: clears existing data and re-inserts.
Run from backend/ directory: python seed.py
"""
from datetime import datetime, timezone

from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.category import Category
from app.models.inventory import Inventory
from app.models.product import Product

# Ensure tables exist
Base.metadata.create_all(bind=engine)


def seed():
    db = SessionLocal()
    try:
        # Clear existing data in reverse FK order
        db.query(Inventory).delete()
        db.query(Product).delete()
        db.query(Category).delete()
        db.commit()

        # --- Categories ---
        categories_data = [
            Category(
                id=1,
                name="Pocket Knives",
                description="Compact folding knives for everyday carry and outdoor use.",
            ),
            Category(
                id=2,
                name="Daggers",
                description="Double-edged blades crafted for collectors and enthusiasts.",
            ),
            Category(
                id=3,
                name="Swords",
                description="Full-length blades from historical traditions around the world.",
            ),
        ]
        db.add_all(categories_data)
        db.commit()
        print(f"Inserted {len(categories_data)} categories")

        # --- Products ---
        now = datetime.now(timezone.utc)
        products_data = [
            # Pocket Knives (category_id=1)
            Product(
                name="Bowie Knife",
                description="A classic clip-point blade with a hardwood handle, ideal for camping and outdoor survival. Features a full tang construction for maximum durability.",
                price=1299.99,
                material="Damascus Steel",
                image_url="assets/images/products/bowie-knife.jpg",
                category_id=1,
                created_at=now,
            ),
            Product(
                name="Gurkha Kukri",
                description="Traditional Nepalese curved blade, perfect for chopping and slicing. The inward-curving edge delivers powerful cuts with minimal effort.",
                price=1599.99,
                material="Damascus Steel",
                image_url="assets/images/products/gurkha-kukri.jpg",
                category_id=1,
                created_at=now,
            ),
            Product(
                name="Jack Knife",
                description="A versatile folding pocket knife with a slip joint mechanism. Compact enough for everyday carry, rugged enough for field work.",
                price=499.99,
                material="Tempered Steel",
                image_url="assets/images/products/jack-knife.jpg",
                category_id=1,
                created_at=now,
            ),
            Product(
                name="Swiss Army Knife",
                description="Multi-tool folding knife with blade, can opener, screwdriver, and scissors. The ultimate pocket companion for any situation.",
                price=899.99,
                material="Tempered Steel",
                image_url="assets/images/products/swiss-army-knife.jpg",
                category_id=1,
                created_at=now,
            ),
            # Daggers (category_id=2)
            Product(
                name="Bowie Dagger",
                description="A double-edged variant of the legendary Bowie design. Hand-forged with a crossguard and pommel for balanced handling.",
                price=2499.99,
                material="Damascus Steel",
                image_url="assets/images/products/bowie-dagger.jpg",
                category_id=2,
                created_at=now,
            ),
            Product(
                name="Kris Dagger",
                description="An asymmetrical wavy-bladed dagger originating from Southeast Asia. Each blade features unique flame-pattern Damascus layering.",
                price=3299.99,
                material="Damascus Steel",
                image_url="assets/images/products/kris-dagger.jpg",
                category_id=2,
                created_at=now,
            ),
            Product(
                name="Push Dagger",
                description="A compact T-handled dagger designed for close-quarters use. The ergonomic grip ensures secure handling under all conditions.",
                price=1199.99,
                material="Tempered Steel",
                image_url="assets/images/products/push-dagger.jpg",
                category_id=2,
                created_at=now,
            ),
            # Swords (category_id=3)
            Product(
                name="Japanese Katana",
                description="Traditional curved single-edged sword with a circular tsuba guard. Hand-forged using ancient Japanese smithing techniques.",
                price=8999.99,
                material="High Carbon Steel",
                image_url="assets/images/products/japanese-katana.jpg",
                category_id=3,
                created_at=now,
            ),
            Product(
                name="Sabre",
                description="A curved cavalry sword designed for mounted combat. Features a knuckle guard and leather-wrapped grip.",
                price=5499.99,
                material="High Carbon Steel",
                image_url="assets/images/products/sabre.jpg",
                category_id=3,
                created_at=now,
            ),
            Product(
                name="Claymore",
                description="A massive two-handed Scottish greatsword with a distinctive cross-hilt. Historically wielded by Highland warriors in battle.",
                price=12999.99,
                material="High Carbon Steel",
                image_url="assets/images/products/claymore.jpg",
                category_id=3,
                created_at=now,
            ),
        ]
        db.add_all(products_data)
        db.commit()
        print(f"Inserted {len(products_data)} products")

        # --- Inventory ---
        # Refresh products to get their IDs
        all_products = db.query(Product).all()
        stock_levels = [25, 15, 40, 35, 10, 8, 20, 5, 12, 3]
        inventory_data = []
        for i, product in enumerate(all_products):
            qty = stock_levels[i] if i < len(stock_levels) else 10
            inventory_data.append(
                Inventory(
                    product_id=product.id,
                    quantity_available=qty,
                    last_updated=now,
                )
            )
        db.add_all(inventory_data)
        db.commit()
        print(f"Inserted {len(inventory_data)} inventory records")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
    print("Seeding complete!")
