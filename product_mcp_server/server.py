#!/bin/python3

from fastmcp import FastMCP
import requests

mcp = FastMCP("Product MCP Server")

@mcp.tool
def get_product_id(id: int):
    """ Retriving the information of a product by it's unique ID,

        this tool would be used when the user explicitly provides you with a product's ID
        return the product's ID, SKU and Name for validation """
    response = requests.get("API WHEN WE GET IT")

    product = response.json()
    return {
        "id": product["id"],
        "sku": product["sku"],
        "name": product["name"]
    }


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
