"""
Open Food Facts API Client (Member 1)

Retrieves external product metadata by barcode from Open Food Facts API v2.
"""
from typing import Optional
import urllib.request
import json
from schemas.contracts import ProductData, NutritionFacts, IngredientInfo

# Pre-seeded offline fallback dataset for popular commercial packaged products
PRESEEDED_PRODUCTS = {
    "8901246000422": {
        "product_name": "Tomato Ketchup (Classic Blend)",
        "brand": "Del Monte",
        "ingredients": [
            "Water",
            "Tomato Paste (29%)",
            "Sugar",
            "Liquid Glucose",
            "Iodised Salt",
            "Acidity Regulator (INS 260)",
            "Thickener (INS 1422, INS 415)",
            "Spices and Condiments",
            "Preservative (INS 211)",
            "Onion Powder",
            "Garlic Powder"
        ],
        "nutrition": {
            "energy_kcal": 132.0,
            "fat_g": 0.2,
            "saturated_fat_g": 0.05,
            "sugars_g": 28.5,
            "sodium_mg": 860.0,
            "protein_g": 1.2,
            "fiber_g": 0.8
        },
        "allergens": [],
        "categories": ["Condiments", "Sauces", "Tomato Ketchups"]
    },
    "890428700345": {
        "product_name": "Tomato Ketchup (Classic Blend)",
        "brand": "Del Monte",
        "ingredients": [
            "Water",
            "Tomato Paste (29%)",
            "Sugar",
            "Liquid Glucose",
            "Iodised Salt",
            "Acidity Regulator (INS 260)",
            "Thickener (INS 1422, INS 415)",
            "Spices and Condiments",
            "Preservative (INS 211)",
            "Onion Powder",
            "Garlic Powder"
        ],
        "nutrition": {
            "energy_kcal": 132.0,
            "fat_g": 0.2,
            "saturated_fat_g": 0.05,
            "sugars_g": 28.5,
            "sodium_mg": 860.0,
            "protein_g": 1.2,
            "fiber_g": 0.8
        },
        "allergens": [],
        "categories": ["Condiments", "Sauces", "Tomato Ketchups"]
    },
    "8901058852219": {
        "product_name": "Maggi 2-Minute Instant Noodles (Masala)",
        "brand": "Nestle",
        "ingredients": [
            "Refined Wheat Flour (Maida)",
            "Palm Oil",
            "Iodised Salt",
            "Wheat Gluten",
            "Mineral (Calcium Carbonate)",
            "Thickeners (508, 412)",
            "Acidity Regulators (501(i), 500(i))",
            "Humectant (451(i))",
            "Mixed Spices (Onion Powder, Coriander, Turmeric, Cumin, Red Chilli)"
        ],
        "nutrition": {
            "energy_kcal": 427.0,
            "fat_g": 15.7,
            "saturated_fat_g": 6.8,
            "sugars_g": 2.2,
            "sodium_mg": 1020.0,
            "protein_g": 8.0,
            "fiber_g": 3.6
        },
        "allergens": ["gluten", "wheat"],
        "categories": ["Noodles", "Instant Foods"]
    },
    "8901499009843": {
        "product_name": "Parle-G Original Gluco Biscuits",
        "brand": "Parle",
        "ingredients": [
            "Refined Wheat Flour (Maida)",
            "Sugar",
            "Refined Palm Oil",
            "Invert Sugar Syrup",
            "Raising Agents [503(ii), 500(ii)]",
            "Milk Solids",
            "Iodised Salt",
            "Emulsifier [322(i)]",
            "Dough Conditioner [223]"
        ],
        "nutrition": {
            "energy_kcal": 454.0,
            "fat_g": 13.0,
            "saturated_fat_g": 6.0,
            "sugars_g": 26.5,
            "sodium_mg": 280.0,
            "protein_g": 6.5,
            "fiber_g": 1.5
        },
        "allergens": ["gluten", "wheat", "milk", "soy"],
        "categories": ["Biscuits", "Snacks"]
    },
    "8901030018046": {
        "product_name": "Good Day Butter Cookies",
        "brand": "Britannia",
        "ingredients": [
            "Refined Wheat Flour (Maida)",
            "Sugar",
            "Edible Vegetable Oil (Palm)",
            "Butter (2%)",
            "Invert Sugar Syrup",
            "Milk Solids",
            "Raising Agents (503(ii), 500(ii))",
            "Iodised Salt",
            "Emulsifiers (322, 471)"
        ],
        "nutrition": {
            "energy_kcal": 492.0,
            "fat_g": 22.0,
            "saturated_fat_g": 10.5,
            "sugars_g": 23.0,
            "sodium_mg": 310.0,
            "protein_g": 6.0,
            "fiber_g": 1.2
        },
        "allergens": ["gluten", "wheat", "milk", "soy"],
        "categories": ["Biscuits", "Cookies"]
    }
}


class OpenFoodFactsClient:
    """Client for fetching product details by barcode."""

    BASE_URL = "https://world.openfoodfacts.org/api/v2/product"

    def fetch_by_barcode(self, barcode: str) -> Optional[ProductData]:
        """
        Fetch product details by barcode string.
        Returns ProductData instance or checks pre-seeded database, else None.
        """
        clean_code = str(barcode).strip()
        url = f"{self.BASE_URL}/{clean_code}.json"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "FoodIntellect/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                if resp.status == 200:
                    payload = json.loads(resp.read().decode("utf-8"))
                    if payload.get("status") == 1 and "product" in payload:
                        p = payload["product"]
                        nutriments = p.get("nutriments", {})
                        ingredients_text = p.get("ingredients_text_en") or p.get("ingredients_text") or ""
                        ing_list = [i.strip() for i in ingredients_text.split(",") if i.strip()]

                        nutrition = NutritionFacts(
                            energy_kcal=nutriments.get("energy-kcal_100g") or nutriments.get("energy-kcal"),
                            fat_g=nutriments.get("fat_100g") or nutriments.get("fat"),
                            saturated_fat_g=nutriments.get("saturated-fat_100g"),
                            sugars_g=nutriments.get("sugars_100g") or nutriments.get("sugars"),
                            sodium_mg=(nutriments.get("sodium_100g") or 0) * 1000 if nutriments.get("sodium_100g") else None,
                            protein_g=nutriments.get("proteins_100g"),
                            fiber_g=nutriments.get("fiber_100g"),
                        )

                        return ProductData(
                            product_id=clean_code,
                            product_name=p.get("product_name", "Unknown Product"),
                            brand=p.get("brands", "Unknown Brand"),
                            barcode=clean_code,
                            ingredients=ing_list,
                            nutrition=nutrition,
                            allergens=p.get("allergens_tags", []),
                            categories=p.get("categories_tags", []),
                            image_url=p.get("image_url"),
                            source="openfoodfacts",
                        )
        except Exception:
            pass

        # Fallback to pre-seeded catalog
        if clean_code in PRESEEDED_PRODUCTS:
            seed = PRESEEDED_PRODUCTS[clean_code]
            return ProductData(
                product_id=clean_code,
                product_name=seed["product_name"],
                brand=seed["brand"],
                barcode=clean_code,
                ingredients=seed["ingredients"],
                nutrition=NutritionFacts(**seed["nutrition"]),
                allergens=seed["allergens"],
                categories=seed["categories"],
                source="openfoodfacts"
            )

        return None
