from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import requests

load_dotenv()

app = FastAPI()

# connect to mongo
client = MongoClient(os.getenv("MONGO_URI"))
db = client["inventory"]
collection = db["products"]


# pydantic model for adding a new product
class Product(BaseModel):
    ProductID: int
    Name: str
    UnitPrice: float
    StockQuantity: int
    Description: str


# helper to strip mongo _id from results
def clean(product):
    product.pop("_id", None)
    return product


# return a single product by id
@app.get("/getSingleProduct")
def get_single_product(ProductID: int):
    product = collection.find_one({"ProductID": ProductID})
    if not product:
        raise HTTPException(status_code=404, detail="product not found")
    return clean(product)


# return all products
@app.get("/getAll")
def get_all():
    products = list(collection.find())
    return [clean(p) for p in products]


# add a new product
@app.post("/addNew")
def add_new(product: Product):
    existing = collection.find_one({"ProductID": product.ProductID})
    if existing:
        raise HTTPException(status_code=400, detail="product id already exists")
    collection.insert_one(product.dict())
    return {"message": "product added successfully"}


# delete a product by id
@app.delete("/deleteOne")
def delete_one(ProductID: int):
    result = collection.delete_one({"ProductID": ProductID})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="product not found")
    return {"message": "product deleted successfully"}


# return all products starting with a given letter
@app.get("/startsWith")
def starts_with(letter: str):
    if len(letter) != 1:
        raise HTTPException(status_code=400, detail="please provide a single letter")
    products = list(collection.find({"Name": {"$regex": f"^{letter}", "$options": "i"}}))
    return [clean(p) for p in products]


# return products in batches of 10 between start and end product ids
@app.get("/paginate")
def paginate(start: int, end: int):
    products = list(
        collection.find({"ProductID": {"$gte": start, "$lte": end}}).limit(10)
    )
    return [clean(p) for p in products]


# convert product price from usd to euros
@app.get("/convert")
def convert(ProductID: int):
    product = collection.find_one({"ProductID": ProductID})
    if not product:
        raise HTTPException(status_code=404, detail="product not found")

    api_key = os.getenv("EXCHANGE_API_KEY")
    response = requests.get(f"https://v6.exchangerate-api.com/v6/{api_key}/latest/USD")

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="failed to fetch exchange rate")

    rate = response.json()["conversion_rates"]["EUR"]
    price_in_euros = round(product["UnitPrice"] * rate, 2)

    return {
        "ProductID": product["ProductID"],
        "Name": product["Name"],
        "UnitPrice_USD": product["UnitPrice"],
        "UnitPrice_EUR": price_in_euros,
        "ExchangeRate": rate
    }
