#!/bin/python3

from fastmcp import FastMCP
import requests
import textwrap

BASE_URL="http://localhost:5001"

mcp = FastMCP("Product MCP Server")

@mcp.tool
def get_product_id(id: int):
    """ Retriving the information of a product by it's unique ID,

        this tool would be used when the user explicitly provides you with a product's ID
        return the product's ID, SKU and Name for validation """
    response = requests.get(f"{BASE_URL}/api/v1/products/{id}")
    if response.status_code != 200:
        return f"API Error {response.status_code}"
    else:
        product = response.json()
        if not product:
            return "No Data Found"
        else:
            return {
                "id": product["id"],
                "sku": product["sku"],
                "name": product["name"],
                "Price": product["unit_price"]
            }


@mcp.tool
def get_product_sku(sku_prefix: str):
    """Retrieve all products whose SKU starts with the given prefix (e.g. "HB-S").

    Use this tool if the client/user provides a full or partial SKU.
    Returns a list of matching products, each with SKU, Name and Price.
    """
    prefix = (sku_prefix or "").strip()
    if not prefix:
        return {"error": "No SKU provided"}

    try:
        response = requests.get(f"{BASE_URL}/api/v1/products", params={"sku": prefix})
        response.raise_for_status()
        data = response.json()
    except ValueError:
        return {"error": "API returned invalid JSON"}

    if isinstance(data, dict):
        data = data.get("results", [data])

    matches = [
        p for p in (data or [])
        if str(p.get("sku", "")).startswith(prefix)
    ]

    if not matches:
        return {"error": "No Data Found", "matches": []}

    return {
        "count": len(matches),
        "matches": [
            {
                "Sku": p.get("sku"),
                "Name": p.get("name"),
                "Price $": p.get("unit_price"),
            }
            for p in matches
        ],
    }



@mcp.tool
def get_product_name(name: str):
    """Retrieve product information based on a full or partial product name.

    Use this tool when the user provides the name of a product.
    Returns a list of all matching products, each with ID, Name and Price.
    """
    if not name:
        return {"error": "No product name provided"}

    try:
        response = requests.get(
            f"{BASE_URL}/api/v1/products/search",
            params={"q": name},
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}
    except ValueError:
        return {"error": "API returned invalid JSON"}

    if isinstance(data, dict):
        data = data.get("results", [data])

    if not data:
        return {"error": "No Data Found", "matches": []}

    return {
        "count": len(data),
        "matches": [
            {
                "ID": p.get("id"),
                "Name": p.get("name"),
                "Price": p.get("unit_price"),
            }
            for p in data
        ],
    }
@mcp.tool
def get_product_max_price(price: int):
    """Retrieves product information based on the max price of a product,
    use this tool if the User explicitly asks for a list of products with a maximum price of the number provided,
    Return a list of each product and its price if it isn't discontinued"""
    response = requests.get(f"{BASE_URL}/api/v1/products?min_price=0&max_price={price}&sort=unit_price")

    if response.status_code != 200:
        return f"API Error {response.status_code}"

    data = response.json()

    if isinstance(data, list):
        products = data
    elif isinstance(data, dict):
        products = data.get("products") or data.get("items") or data.get("data") or []
    else:
        return f"Unexpected API response: {str(data)[:200]}"

    lines = [
        f"Name: {p['name']}\nID: {p['id']}\nPrice: {p['unit_price']}"
        for p in products
        if isinstance(p, dict) and not p.get("discontinued")
    ]

    return "\n\n".join(lines) if lines else "No Products in price range"


@mcp.tool
def list_all_products():
    """List all available products in the database, so if one is listed as 'discontinued',
    it will not be included

    Use this tool if explicitly asked for all available products"""



if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8002)
