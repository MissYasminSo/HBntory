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
    """ Get one product by its unique product ID.

    Use this when the user gives a product ID (for example "product 42" or
    "ID 1042"). An ID is a whole number. Do not use it when the user gives a
    product name, a SKU code with letters or dashes, or a price limit.

    Input:
    - product_id (integer). Use the number the user gave, as a plain whole
    number. Never guess an ID. If the user's number is unclear, ask them.

    Output (JSON):
    - A single product with {product_id, sku, name}. It does not include price
    or stock. If the user also asked for price or stock, say this lookup
    doesn't return it, and use the name or branch tools instead.
    - Give the ID, SKU and name exactly as returned.
    - If no product is found, say there is no product with that ID. Ask the
    user to check the number. Do not suggest other products from memory.
    - If the call fails, do not invent a product. Tell the user you couldn't
    retrieve the information right now. """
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
                "Price $": product["unit_price"]
            }


@mcp.tool
def get_product_sku(sku_prefix: str):
    """Find products whose SKU starts with a given prefix.

    Use this when the user gives a SKU, full or partial (for example "HB-S" or
    "HB-S-1042"). A SKU is a short code of letters, numbers and dashes, not a
    product name. Do not use it when the user gives a product name or a price
    limit.

    Input:
    - sku_prefix (string). Copy the code exactly as the user wrote it, with the
    same dashes and letters. Do not add, remove or fix characters. If the
    user gave a full SKU, pass the full SKU.

    Output (JSON):
    - "products" is a list of {sku, name, price}. A short prefix can match many
    products.
    - If there is one match, give its SKU, name and price exactly as returned.
    - If there are several matches, list each SKU, name and price. If there are
    more than 10, list the first 10 and say how many more there are.
    - If the list is empty, say no product was found with that SKU. Ask the user
    to check the code. Do not suggest SKUs or products from memory.
    - If the call fails, do not invent products. Tell the user you couldn't
    retrieve the information right now."""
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
    """Find products by full or partial name.

    Use this when the user gives a product name, or part of one (for example
    "do you have any mugs?" or "how much is the Blue Mug?"). Do not use it to
    list all products or when the user gives only a price limit.

    Input:
    - name (string). Use the words the user gave, without extra words like
    "the" or "please". Do not correct spelling or guess a different name.

    Output (JSON):
    - "products" is a list of {id, name, price}. It may contain more
    than one match.
    - If there is one match, give its name and price exactly as returned.
    - If there are several matches, list each name and price, or ask which one
    the user means if they wanted a single product.
    - If the list is empty, say you couldn't find a product with that name. Ask
    the user to check the spelling or try another word. Do not suggest
    products from memory.
    - If the call fails, do not invent products. Tell the user you couldn't
    retrieve the information right now."""
    query = (name or "").strip()
    if not query:
        return {"error": "No product name provided"}

    try:
        response = requests.get(
            f"{PRODUCT_URL}/api/v1/products/search",
            params={"q": query, "limit": product_count},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}
    except requests.exceptions.RequestException:
        return {"error": "Could not reach product service"}
    except ValueError:
        return {"error": "API returned invalid JSON"}

    if isinstance(data, dict):
        data = data.get("results") or data.get("products") or []

    words = query.lower().split()
    matches = [
        p for p in data
        if all(w in str(p.get("name", "")).lower() for w in words)
    ]

    return {"products": [formatter(p) for p in matches]}

@mcp.tool
def get_product_max_price(max_price: float):
    """Find products priced at or below a maximum price.

    Use this when the user asks for products under, below, up to, or at most a
    given price (for example "what can I get for under 20?"). Do not use it for
    a specific named product or when no price limit is given.

    Input:
    - max_price (number). Use the number the user gave, without a currency
    symbol. If the user gave no number, ask them for one. Never guess it.

    Output (JSON):
    - "products" is a list of {product_id, name, price}. Every price is at or
    below max_price. Discontinued products are never included.
    - Show each product with its name and price exactly as returned. If there
    are many, list the first 10 and say how many more there are.
    - If the list is empty, say no products were found at or under that price.
    Do not suggest products from memory.
    - If the call fails, do not invent products. Tell the user you couldn't
    retrieve the list right now."""
    try:
        limit = float(max_price)
    except (TypeError, ValueError):
        return {"error": "max_price must be a number"}

    try:
        response = requests.get(f"{PRODUCT_URL}/api/v1/products", params={"limit": product_count})
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}
    except requests.exceptions.RequestException:
        return {"error": "Could not reach product service"}
    except ValueError:
        return {"error": "API returned invalid JSON"}

    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = data.get("results") or []
    else:
        return {"error": "Unexpected API response"}

    products = []
    for p in items:
        if not isinstance(p, dict) or p.get("discontinued"):
            continue
        try:
            price = float(p.get("unit_price"))
        except (TypeError, ValueError):
            continue
        if price <= limit:
            products.append({
                "product_id": p.get("id"),
                "name": p.get("name"),
                "price": price,
            })

    products.sort(key=lambda x: x["price"])
    return {"products": products}

@mcp.tool
def list_all_products():
    """List all products that are currently available.

    Use this when the user asks to list, show or display all products, or asks a
    general question that is not about one specific product (for example "what do
    you sell?"). Do not use it when the user names a specific product or SKU.

    Input:
    - none

    Output (JSON):
    - Each product has: product_id, name, price (and any other fields returned).
    - Discontinued products are never included. If the user asks about a product
    that is not in the list, say you don't have it available. Do not say it is
    discontinued, because you can't tell the difference between discontinued
    and nonexistent.
    - If the list is empty or the call fails, do not invent products. Tell the
  user you couldn't retrieve the product list right now."""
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
    """Get the stock of every product at ONE branch.

    Use this when the user asks what is in stock at a branch, or how many of a
    product a branch has.

    Input:
    - branch_id (integer). If the user gave a branch NAME, get the ID first with
    find_branch. Never guess an ID.

    Output (JSON):
    - ok = true: "products" is a list of {product_id, name, price, quantity}.
    Show the user the products they asked about, with name, price and quantity
    exactly as returned.
    - ok = false: do not invent stock numbers. Tell the user you couldn't
    retrieve the stock right now.    """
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
                continue              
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
@mcp.tool
def list_all_branches():
    """List all active branches.

    Use this when the user asks to list, show or display all branches, or asks
    a general question that is not about one specific branch (for example
    "where are your stores?" or "which branches do you have?"). Do not use it
    when the user names a specific branch or branch ID.

    Input:
    - none

    Output (JSON):
    - count: the number of branches returned.
    - branches: a list where each branch has an id and a name (and any other
      fields returned).
    - Inactive or closed branches are never included. If the user asks about
      a branch that is not in the list, say you don't have it available. Do not
      say it is closed or inactive, because you can't tell the difference
      between a closed branch and one that doesn't exist.
    - If the list is empty or the call fails, do not invent branches. Tell the
      user you couldn't retrieve the branch list right now.
    """
    try:
        response = requests.get(f"{STOCK_URL}/branches")
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.HTTPError:
        return {"error": f"API Error {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {e}"}
    except ValueError:
        return {"error": "Invalid response from branch service"}

    if isinstance(data, list):
        branches = data
    else:
        branches = data.get("results", [])

    return {
        "count": len(branches),
        "branches": [
            {
                "id": branch.get("id"),
                "name": branch.get("name"),
            }
            for branch in branches
        ],
    }

@mcp.tool
def get_product_stock_at_branch(branch_id: int, product_id: int):
    """Get the stock of ONE specific product at ONE specific branch.

    Use this when the user asks whether a particular product is in stock at a
    particular branch, or how many of it that branch has (for example "does the
    Collins St branch have the blue kettle?").

    Do not use this to list everything a branch stocks, or when the user has not
    named a product.

    Input:
    - branch_id (integer). If the user gave a branch NAME, get the ID first with
      find_branch. Never guess an ID.
    - product_id (integer). If the user gave a product NAME, get the ID first
      with the product lookup tool. Never guess an ID.

    Output (JSON):
    - found = true: "product" is {product_id, name, price, quantity}. Tell the
      user the name, price and quantity exactly as returned. If quantity is 0,
      say the branch is out of stock.
    - found = false: the branch has no stock record for that product. Tell the
      user that branch doesn't carry it. Do not guess why.
    - "error" is present: do not invent stock numbers. Tell the user you
      couldn't retrieve the stock right now.
    """
    try:
        response = requests.get(
            f"{STOCK_URL}/stocks/branch/{branch_id}",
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

    if isinstance(stock_rows, dict):
        stock_rows = stock_rows.get("results") or stock_rows.get("items") or []

    stock = next(
        (row for row in stock_rows if str(row.get("product_id")) == str(product_id)),
        None,
    )

    if stock is None:
        return {
            "found": False,
            "branch_id": branch_id,
            "product_id": product_id,
        }

    try:
        product_response = requests.get(
            f"{PRODUCT_URL}/api/v1/products/{product_id}",
            timeout=10,
        )
    except requests.exceptions.RequestException as e:
        return {"error": f"Product API connection error: {e}"}

    if product_response.status_code != 200:
        return {
            "error": "Product not found or product API error",
            "status_code": product_response.status_code,
        }

    try:
        product = product_response.json()
    except ValueError:
        return {"error": "Product API returned invalid JSON"}

    return {
        "found": True,
        "branch_id": branch_id,
        "product": {
            "product_id": product_id,
            "name": product.get("name"),
            "price": product.get("unit_price"),
            "quantity": stock.get("quantity"),
        },
    }

if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8002)
