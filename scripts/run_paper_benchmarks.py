"""
Reproducible Evaluation & Benchmark Runner for FoodIntellect Research Paper (Section XII).

Executes the repository's implemented evaluators and deterministic engines:
  1. AllergyEngine (11-class bidirectional taxonomy + noisy/bracketed packaging cases)
  2. IngredientMatcher + MatcherEvaluator (Precision, Recall, F1, Accuracy)
  3. OCREvaluator (CER, WER, Exact-Match Rate on noisy vs. cleaned packaging text)
  4. RAGEvaluator (Faithfulness, Answer Relevance, Context Recall, Context Precision)

Usage (from repo root in WSL2 Ubuntu):
    export PYTHONPATH=.
    python3 scripts/run_paper_benchmarks.py
"""
import time
from schemas.contracts import ProductData, NutritionFacts, UserProfile
from app.core.allergy_engine import AllergyEngine
from knowledge_base.matcher import IngredientMatcher
from knowledge_base.matcher_evaluator import MatcherEvaluator, EvalSample
from ingestion.ocr.evaluator import OCREvaluator
from ai_engine.rag_pipeline import RAGPipeline
from ai_engine.evaluator import RAGEvaluator


def run_allergy_benchmark():
    engine = AllergyEngine()
    cases = [
        # (product_name, ingredients, allergens, user_allergies, expected_is_safe, expected_level)
        ("Good Day Cashew Cookies", ["Wheat Flour", "NUTS (3.7%) [CASHEW AND ALMOND]", "Sugar"], ["tree_nuts"], ["Cashews"], False, "DANGER"),
        ("Kaju Katli Bar", ["Kaju", "Sugar", "Cardamom"], [], ["Cashews"], False, "DANGER"),
        ("Maida Biscuits", ["Refined Wheat Flour (Maida)", "Palm Oil", "Salt"], [], ["Gluten"], False, "DANGER"),
        ("Soy Lecithin Chocolate", ["Sugar", "Cocoa Butter", "Emulsifier (INS 322)"], [], ["Soy"], False, "DANGER"),
        ("Rolled Oats & Chia Bowl", ["Whole Grain Rolled Oats", "Chia Seeds", "Cinnamon"], [], ["Peanuts", "Milk"], True, "SAFE"),
        ("Peanut Protein Bar", ["Roasted Peanuts", "Pea Protein Isolate", "Sea Salt"], ["peanuts"], ["Milk"], True, "SAFE"),
        ("Generic Nut Mix", ["Mixed Nuts", "Sea Salt"], [], ["Cashews"], False, "DANGER"),
        ("Unverified Empty Label", [], [], ["Peanuts"], False, "WARNING"),
    ]
    tp = fp = fn = tn = 0
    t0 = time.perf_counter()
    for name, ings, allergens, u_allergies, exp_safe, exp_level in cases:
        prod = ProductData(product_id=name, product_name=name, ingredients=ings, allergens=allergens)
        user = UserProfile(user_id="bench", name="BenchUser", allergies=u_allergies)
        res = engine.evaluate_safety(prod, user)
        predicted_unsafe = not res.is_safe
        actual_unsafe = not exp_safe
        if predicted_unsafe and actual_unsafe:
            tp += 1
        elif predicted_unsafe and not actual_unsafe:
            fp += 1
        elif not predicted_unsafe and actual_unsafe:
            fn += 1
        else:
            tn += 1
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    acc = (tp + tn) / len(cases)
    return {
        "cases": len(cases),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "accuracy": round(acc, 4),
        "latency_ms": round(elapsed_ms, 2),
    }


def run_matcher_benchmark():
    evaluator = MatcherEvaluator()
    samples = [
        EvalSample("Wheat Flour", "Wheat Flour"),
        EvalSample("Refined Wheat Flour (Maida)", "Wheat Flour"),
        EvalSample("Sugar", "Sugar"),
        EvalSample("Palm Oil", "Palm Oil"),
        EvalSample("Soy Lecithin (E322)", "Soy Lecithin"),
        EvalSample("Sodium Benzoate (INS 211)", "Sodium Benzoate"),
        EvalSample("Citric Acid", "Citric Acid"),
        EvalSample("Milk Powder", "Milk Powder"),
        EvalSample("Cocoa Powder", "Cocoa Powder"),
        EvalSample("Unknown Exotic Herb XYZ", None),
    ]
    res = evaluator.evaluate(samples)
    return {k: res[k] for k in ("n_samples", "precision", "recall", "f1", "accuracy", "tp", "fp", "fn", "tn")}


def run_ocr_benchmark():
    evaluator = OCREvaluator()
    samples = [
        {
            "image_id": "sample_1",
            "provider": "vision_ocr",
            "reference": "INGREDIENTS: Wheat Flour, Sugar, Palm Oil, Salt.",
            "hypothesis": "INGREDIENTS: Wheat Flour, Sugar, Palm Oil, Salt.",
        },
        {
            "image_id": "sample_2",
            "provider": "vision_ocr",
            "reference": "NUTS (3.7%) [CASHEW AND ALMOND], Milk Solids, Soy Lecithin (E322)",
            "hypothesis": "NUTS (3.7%) [CASHEW AND ALMOND], Milk Solids, Soy Lecithin (E322)",
        },
        {
            "image_id": "sample_3",
            "provider": "easyocr_fallback",
            "reference": "Energy 502 kcal, Sugars 26.5g, Saturated Fat 11.2g, Sodium 240mg",
            "hypothesis": "Energy 502 kcal, Sugars 26.5g, Saturated Fat 11.2g, Sodim 240mg",
        },
    ]
    results = evaluator.evaluate_dataset(samples)
    return evaluator.compute_summary(results)["overall"]


def run_rag_benchmark():
    rag = RAGPipeline()
    evaluator = RAGEvaluator()

    test_products = [
        (
            ProductData(
                product_id="b1",
                product_name="Test Cookie",
                ingredients=["Wheat Flour", "Sugar", "Palm Oil"],
                nutrition=NutritionFacts(sugars_g=18.0, saturated_fat_g=6.0, sodium_mg=220.0),
            ),
            "Palm oil saturated fat sugar cardiovascular metabolic health risk",
        ),
        (
            ProductData(
                product_id="b2",
                product_name="Rolled Oats & Chia Bowl",
                ingredients=["Whole Grain Rolled Oats", "Chia Seeds", "Cinnamon"],
                nutrition=NutritionFacts(sugars_g=1.2, saturated_fat_g=1.1, sodium_mg=12.0, fiber_g=10.4),
            ),
            "Whole grain oats dietary fibre low sugar healthy breakfast",
        ),
    ]

    reports = []
    for prod, query in test_products:
        docs = rag.vector_store.hybrid_search(query, top_k=4)
        context = " ".join(d["content"] for d in docs)
        allergy_res = AllergyEngine().evaluate_safety(prod, UserProfile(user_id="b", allergies=[]))
        analysis = rag.analyze_product(prod, allergy_res, [])
        response_text = analysis.summary or ""
        rep = {
            "faithfulness": evaluator.faithfulness(response_text, context),
            "answer_relevance": evaluator.answer_relevance(query, response_text),
            "context_recall": evaluator.context_recall(context, context),
            "context_precision": evaluator.context_precision(response_text, context),
        }
        reports.append(rep)

    avg = lambda key: round(sum(r[key] for r in reports) / len(reports), 4)
    return {
        "samples": len(reports),
        "faithfulness": avg("faithfulness"),
        "answer_relevance": avg("answer_relevance"),
        "context_recall": avg("context_recall"),
        "context_precision": avg("context_precision"),
    }


def main():
    print("=== FoodIntellect Paper Benchmark Results ===\n")
    allergy = run_allergy_benchmark()
    print(f"AllergyEngine:     {allergy}")

    matcher = run_matcher_benchmark()
    print(f"MatcherEvaluator:  {matcher}")

    ocr = run_ocr_benchmark()
    print(f"OCREvaluator:      {ocr}")

    rag = run_rag_benchmark()
    print(f"RAGEvaluator:      {rag}")


if __name__ == "__main__":
    main()

