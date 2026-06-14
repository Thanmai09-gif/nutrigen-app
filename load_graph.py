# load_graph.py
# Reads foods.json and loads it into Neo4j

import json
from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "nutrigen123")

def load_foods(driver, foods):
    with driver.session() as session:
        for food in foods:
            session.run("""
                MERGE (f:Food {label: $label})
                SET f.name = $name,
                    f.fdcId = $fdcId
            """, label=food["label"], name=food["name"], fdcId=food.get("fdcId"))

            for nutrient, value in food.get("nutrients_per_100g", {}).items():
                session.run("""
                    MATCH (f:Food {label: $label})
                    MERGE (n:Nutrient {name: $nutrient})
                    MERGE (f)-[:CONTAINS {per_100g: $value}]->(n)
                """, label=food["label"], nutrient=nutrient, value=value)

            print(f"  Loaded: {food['name']}")

def main():
    with open("foods.json") as f:
        foods = json.load(f)

    print(f"Connecting to Neo4j...")
    driver = GraphDatabase.driver(URI, auth=AUTH)
    driver.verify_connectivity()
    print(f"Connected. Loading {len(foods)} foods...")

    load_foods(driver, foods)
    driver.close()
    print("\nDone! All foods loaded into Neo4j.")

if __name__ == "__main__":
    main()
    