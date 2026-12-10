#!/bin/python3

from fastmcp import FastMCP
import requests
import textwrap

mcp = FastMCP("Product MCP Server")

@mcp.tool
def get_product_id(id: int):
    """ Retriving the information of a product by it's unique ID,

        this tool would be used when the user explicitly provides you with a product's ID
        return the product's ID, SKU and Name for validation """
    response = requests.get(f"API WHEN WE GET IT/api/v1/products/{id}")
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
                "Price": product["price"]
            }


@mcp.tool
def get_product_sku(sku: str):
    """ Retriving Product information based on the item's unique SKU,

        Use the following tool if the client/user provides you with the product's SKU
        return the product's SKU, Name and Price
        The returned result can be slightly manipulated to accomadate the wanted result"""
    response = requests.get(f"API/api/v1/products/{sku}")
    if response.status_code != 200:
        return f"API Error {response.status_code}"
    else:
        product = response.json()
        if not product:
            return "No Data Found"
        else:
            return {
                "Sku": product["sku"],
                "Name": product["name"],
                "Price $": product["price"]
            }



@mcp.tool
def get_product_name(name: str):
    """Retriving the Products information based on the provided name,

        Use this tool when the user  explicitly provides the name of the product,
        if they give a partial name, match all cases where it is correct,
        Return the product's name, price and ID"""

    response = requests.get(f"API/api/v1/products/search",
                            param={"q", name},)
    if response.status_code != 200:
        return f"API Error {response.status_code}"
    else:
        product = response.json()
        if not product:
            return "No Data Found"
        else:
            return {
                "ID": product["id"],
                "Name": product["name"],
                "Price": product["price"]
                }

@mcp.tool
def get_product_max_price(price: int):
    """Retrieves product information based on the max price of a product,
        use this tool if the User explicitly asks for a list of products with a maximum price of the number provided,
        Return a dictionary of each product and it's price if it isn't discontinued"""
    response = requests.get(f"API/api/v1/products?max_price={price}&sort=unit_price")
    if response.status_code != 200:
        return f"API Error {response.status_code}"
    else:
        products = response.json()
        if not products:
            return "No Products in price range"
        else:
            lines = [
                textwrap.dedent(f"""\
                Name: {product['name']} 
                ID: {product['id']}
                Price: {product['price']}""")
                    for product in products]
            return "\n\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
