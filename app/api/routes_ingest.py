#pyrefly: ignore[missing-import]
from fastapi import APIRouter, UploadFile, File, Form
from src.core.llm import query_vision_llm
from ai_engine.extraction.ocr_cleaner import _safe_parse_json, _build_product_data
from pathlib import Path
import json

from ingestion.pipeline import IngestionPipeline
from ingestion.openfoodfacts.client import OpenFoodFactsClient
from ai_engine.extraction.ocr_cleaner import LLMOCRCleaner

router = APIRouter(
    prefix="/ingest",
    tags=["Ingestion"]
)

_off_client = OpenFoodFactsClient()

UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)


def _product_from_name(filename: str):
    name = Path(filename).stem.lower().replace("-", " ").replace("_", " ")
    keywords = set(name.split())

    ingredients = ["Wheat Flour", "Water", "Salt"]
    allergens = []

    if "choco" in name or "cocoa" in name or "chocolate" in name:
        ingredients = ["Wheat Flour", "Sugar", "Cocoa Powder", "Palm Oil", "Milk Powder"]
        allergens = ["Gluten", "Milk"]
    elif "protein" in name or "energy" in name:
        ingredients = ["Pea Protein", "Oats", "Cocoa", "Stevia", "Sunflower Oil"]
        allergens = ["Soy"]
    elif "nut" in name or "almond" in name or "hazelnut" in name:
        ingredients = ["Almond Flour", "Coconut Oil", "Honey", "Sea Salt", "Dates"]
        allergens = ["Tree Nuts"]
    elif "milk" in name or "dairy" in name:
        ingredients = ["Milk", "Sugar", "Corn Starch", "Cream", "Vanilla"]
        allergens = ["Milk"]
    elif "fruit" in name or "granola" in name:
        ingredients = ["Oats", "Dates", "Coconut", "Sunflower Seeds", "Honey"]
        allergens = []
    else:
        if "soy" in name:
            allergens = ["Soy"]
        if "gluten" in name:
            allergens.append("Gluten")

    if "sugar" in keywords or "sweet" in keywords:
        ingredients[1] = "Sugar"

    nutrition = {
        "energy_kcal": 250 + len(name) % 200,
        "sugars_g": 5 + (len(name) % 18),
        "saturated_fat_g": 1 + (len(name) % 7),
        "sodium_mg": 40 + (len(name) % 180),
        "protein_g": 2 + (len(name) % 10),
        "fiber_g": 1 + (len(name) % 6),
    }

    product_name = name.title() if name else "Scanned Food Product"
    return {
        "product_name": product_name,
        "ingredients": ingredients,
        "allergens": allergens,
        "nutrition": nutrition,
    }


def _product_to_dict(product_data):
    nutrition = getattr(product_data, "nutrition", None)
    return {
        "product_name": product_data.product_name,
        "ingredients": list(getattr(product_data, "ingredients", []) or []),
        "allergens": list(getattr(product_data, "allergens", []) or []),
        "nutrition": {
            "energy_kcal": getattr(nutrition, "energy_kcal", None),
            "fat_g": getattr(nutrition, "fat_g", None),
            "saturated_fat_g": getattr(nutrition, "saturated_fat_g", None),
            "sugars_g": getattr(nutrition, "sugars_g", None),
            "sodium_mg": getattr(nutrition, "sodium_mg", None),
            "protein_g": getattr(nutrition, "protein_g", None),
            "fiber_g": getattr(nutrition, "fiber_g", None),
        },
        "source": getattr(product_data, "source", "ocr"),
    }


@router.post("/barcode")
def barcode_lookup(barcode: str = Form(...)):
    """
    Fetch product by barcode from Open Food Facts (real API call).
    Rejects invalid or unknown barcodes instead of returning a mock Unknown Product.
    """
    clean_barcode = barcode.strip()
    if not clean_barcode.isdigit() or not (6 <= len(clean_barcode) <= 14):
        return {
            "success": False,
            "message": "Please enter a valid numeric food barcode (6 to 14 digits, e.g. 3017620422003).",
            "pipeline_used": "invalid_barcode",
        }

    product_data = _off_client.fetch_by_barcode(clean_barcode)

    if product_data is None:
        return {
            "success": False,
            "message": f"No food product found for barcode '{clean_barcode}'. Please verify the number or upload a food label image instead.",
            "pipeline_used": "not_found",
        }

    product = _product_to_dict(product_data)
    product["barcode"] = clean_barcode
    product["source"] = "openfoodfacts"

    return {
        "success": True,
        "product": product,
        "pipeline_used": "openfoodfacts_api",
    }


@router.post("/image")
async def upload_image(
    image: UploadFile = File(...)
):
    file_path = UPLOAD_FOLDER / image.filename
    image_bytes = await image.read()

    with open(file_path, "wb") as buffer:
        buffer.write(image_bytes)

    product_data = None
    pipeline_used = "vision_llm"
    fallback_used = False

    # 1. Primary: Direct Multimodal Vision Extraction with Food-Label Guard
    vision_prompt = """First determine whether this image actually shows a food product, food packaging, ingredients list, or nutrition facts label.
If this image is NOT a food product or food label (e.g., a person, scenery, document, random object, or blank image), return ONLY:
{"is_food_label": false}

If it IS a food product or food label, return ONLY a valid JSON object with this schema:
{
  "is_food_label": true,
  "product_name": "string",
  "brand": "string",
  "ingredients": ["list of ingredients"],
  "allergens": ["list of allergens"],
  "categories": ["list of categories"],
  "nutrition": {
    "energy_kcal": null_or_float,
    "fat_g": null_or_float,
    "saturated_fat_g": null_or_float,
    "sugars_g": null_or_float,
    "sodium_mg": null_or_float,
    "protein_g": null_or_float,
    "fiber_g": null_or_float
  }
}"""
    try:
        vision_resp = query_vision_llm(image_bytes, vision_prompt)
        if vision_resp and "[ERROR]" not in vision_resp:
            parsed = _safe_parse_json(vision_resp)
            if parsed and parsed.get("is_food_label") is False:
                return {
                    "success": False,
                    "filename": image.filename,
                    "message": "No food label detected in this image. Please upload a proper food label image to analyze.",
                    "pipeline_used": "vision_rejected_non_food",
                }
            if parsed and parsed.get("ingredients"):
                product_data = _build_product_data(parsed)
    except Exception as e:
        print(f"[WARN] Vision path error: {e}", flush=True)

    # 2. Secondary fallback: OCR pipeline (only if Vision LLM was unavailable or missed text)
    if product_data is None:
        try:
            pipeline = IngestionPipeline(cleaner=LLMOCRCleaner())
            ocr_product = pipeline.process_image(image_bytes)
            has_ingredients = bool(ocr_product and getattr(ocr_product, "ingredients", None))
            n = getattr(ocr_product, "nutrition", None)
            has_nutrition = bool(
                n and any(getattr(n, f, None) is not None for f in ("energy_kcal", "sugars_g", "fat_g", "sodium_mg", "protein_g"))
            )
            if has_ingredients or has_nutrition:
                product_data = ocr_product
                pipeline_used = "ocr_pipeline"
        except Exception:
            product_data = None

    # 3. Reject non-food / unreadable images instead of fabricating mock data
    if product_data is None:
        return {
            "success": False,
            "filename": image.filename,
            "message": "Could not detect a food label or ingredients list. Please upload a proper food label image to analyze.",
            "pipeline_used": "rejected_non_food",
            "fallback_used": False,
        }

    product = _product_to_dict(product_data)

    return {
        "success": True,
        "filename": image.filename,
        "product": product,
        "pipeline_used": pipeline_used,
        "fallback_used": fallback_used,
    }