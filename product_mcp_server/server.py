#!/bin/python3

from fastmcp import FastMCP
import requests
import textwrap

PRODUCT_URL="http://localhost:5001"
STOCK_URL="http://localhost:8000"

product_count_query_url = "http://localhost:5001/api/v1/products"
product_count_query_response = requests.get(product_count_query_url)
product_count = product_count_query_response.json()["count"]

mcp = FastMCP("Product MCP Server")


@mcp.tool
def formatter(p: dict) -> dict:
    return{
        "Id": p.get("id"),
        "Sku": p.get("sku"),
        "Name": p.get("name"),
        "Price $": p.get("unit_price")
    }


@mcp.tool
def get_product_id(id: int):
    """ Retriving the information of a product by it's unique ID,

        this tool would be used when the user explicitly provides you with a product's ID
        return the product's ID, SKU and Name for validation """
    response = requests.get(f"{PRODUCT_URL}/api/v1/products/{id}")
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
        response = requests.get(f"{PRODUCT_URL}/api/v1/products", params={"sku": prefix, "limit": product_count})

        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}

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
        "matches": [formatter(p) for p in matches],
    }



@mcp.tool
def get_product_name(name: str):
    """Retrieve product information based on a full or partial product name.

    Use this tool when the user provides the name of a product.
    Returns a list of all matching products, each with ID, Name and Price.
    """
    query = (name or "").strip()
    if not query:
        return {"error": "No product name provided"}

    try:
        response = requests.get(
            f"{PRODUCT_URL}/api/v1/products/search",
            params={"q": name, "limit": product_count},
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}
    except ValueError:
        return {"error": "API returned invalid JSON"}

    if isinstance(data, dict):
        data = data.get("results", [data])
    words = query.lower().split()
    matches = [
    p for p in (data or [])
    if all(w in str(p.get("name", "")).lower() for w in words)]

    if not matches:
        return {"error": "No Data Found", "matches": []}

    return {
        "count": len(data),
        "matches": [formatter(p) for p in data],
    }


@mcp.tool
def get_product_max_price(price: int):
    """Retrieves product information based on the max price of a product,
    use this tool if the User explicitly asks for a list of products with a maximum price of the number provided,
    Return a list of each product and its price if it isn't discontinued"""
    try:
        response = requests.get(f"{PRODUCT_URL}/api/v1/products")
        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}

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
    Use this tool if explicitly asked to get, list or display all products
    or asks a general question that isn't about a specific SKU."""
    try:
        response = requests.get(f"{PRODUCT_URL}/api/v1/products", params={"limit": product_count})
 
        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}
    if isinstance(data, list):
        products = data
    else:
        products =  data.get("results", [])

    return {
        "count": len(products),
        "Products": [formatter(p) for p in products]
    }


@mcp.tool
def product_by_branch(branch_id: int):
    """Get the stock of every product in a branch.

    Use this to see what is in stock at a given branch.
    Refer to the Branches Name
    Returns each product's name, price and quantity in stock
    Always display the asked for information.
    """
    try:
        response = requests.get(
            f"{STOCK_URL}/stocks/branch/{branch_id}",
            params={"limit": product_count},
            timeout=10,
        )
    except requests.exceptions.RequestException as e:
        return {"error": f"Stock API connection error: {e}"}

    if response.status_code != 200:
        return {
            "error": "Branch not found or stock API error",
            "status_code": response.status_code,
        }

    try:
        stock_rows = response.json()
    except ValueError:
        return {"error": "Stock API returned invalid JSON"}

    # Handle a wrapped response like {"results": [...]}
    if isinstance(stock_rows, dict):
        stock_rows = stock_rows.get("results") or stock_rows.get("items") or []

    products = []

    for stock in stock_rows:
        try:
            product_response = requests.get(
                f"{PRODUCT_URL}/api/v1/products/{stock.get('product_id')}",
                timeout=10,
            )
            if product_response.status_code != 200:
                continue  # skip products the product API can't find
            product = product_response.json()
        except (requests.exceptions.RequestException, ValueError):
            continue

        products.append({
            "name": product.get("name"),
            "price": product.get("unit_price"),
            "quantity": stock.get("quantity"),
        })

    return {
        "branch_id": branch_id,
        "count": len(products),
        "products": products,

    }


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8002)
