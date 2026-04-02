import csv
import json
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

# connect to mongo
client = MongoClient(os.getenv("MONGO_URI"))
db = client["inventory"]
collection = db["products"]

def load_csv(filepath):
    products = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # convert types
            row["ProductID"] = int(row["ProductID"])
            row["UnitPrice"] = float(row["UnitPrice"])
            row["StockQuantity"] = int(row["StockQuantity"])
            products.append(row)
    return products

def main():
    products = load_csv("products.csv")

    # drop existing data to avoid duplicates on re-run
    collection.drop()

    result = collection.insert_many(products)
    print(f"inserted {len(result.inserted_ids)} products")

if __name__ == "__main__":
    main()
