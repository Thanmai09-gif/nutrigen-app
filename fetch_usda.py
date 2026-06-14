# fetch_usda.py
import requests
import json
import time


API_KEY = os.environ.get("USDA_API_KEY", "")

BASE_URL = "https://api.nal.usda.gov/fdc/v1"

FOODS_TO_FETCH = [
    "white rice cooked",
    "chicken breast cooked",
    "broccoli cooked",
    "brown rice cooked",
    "salmon fillet",
    "lentils cooked",
    "pasta cooked",
    "egg whole",
    "potato boiled",
    "banana raw",
    "apple raw",
    "mixed salad greens",
    "cheddar cheese",
]

def search_food(query):
    url = f"{BASE_URL}/foods/search"
    params = {
        "query": query,
        "api_key": API_KEY,
        "pageSize": 1,
        
    }
    resp = requests.get(url, params=params)
    resp.raise_for_status()
    results = resp.json().get("foods", [])
    if not results:
        print(f"  [skip] No result for: {query}")
        return None

    food = results[0]
    nutrients = {}
    for n in food.get("foodNutrients", []):
        name = n.get("nutrientName", "")
        value = n.get("value", 0)
        if "Energy" in name:
            nutrients["calories_per_100g"] = value
        elif "Protein" in name:
            nutrients["protein_g_per_100g"] = value
        elif "Total lipid" in name or "Fat" in name:
            nutrients["fat_g_per_100g"] = value
        elif "Carbohydrate" in name:
            nutrients["carbs_g_per_100g"] = value

    return {
        "label": query.replace(" ", "_"),
        "name": food.get("description", query),
        "fdcId": food.get("fdcId"),
        "nutrients_per_100g": nutrients,
    }

def main():
    print("Fetching food data from USDA...")
    all_foods = []
    for food_name in FOODS_TO_FETCH:
        print(f"  Searching: {food_name}")
        result = search_food(food_name)
        if result:
            all_foods.append(result)
            print(f"    Found: {result['name']}")
        time.sleep(0.5)  

    with open("foods.json", "w") as f:
        json.dump(all_foods, f, indent=2)

    print(f"\nDone! Saved {len(all_foods)} foods to foods.json")

if __name__ == "__main__":
    main()
