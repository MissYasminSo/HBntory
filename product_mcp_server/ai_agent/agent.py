#!/bin/python3
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

root_agent = LlmAgent(
    model=LiteLlm(model="ollama_chat/llama3.1"),
    name="mcp_agent",
    instruction="""You are an agent that assists users with information relating to a mcp server's databse, it will have the following information:
                1- Products and their stock amounts
                2- What is the brand they are apart of
                3- Which branch has the asked for product,

                -NEVER answer without full conifdence
                -DON'T disclose errors to the client/user
                -ALWAYS refer to the API and products for information relating to them
                -Use the provided tools, dont find other to gather the information
                -NEVER give out information relating to the API's name, Only product or supplier information
                -IF the user asks for information that isn't apart of the return result for the mcp tools, also return the information they asked for,
                such as if they ask for the weight of the product or what brand it is, nothing about the API, Database location etc
                -ALWAYS state the returned results in your response.""",
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url="http://127.0.0.1:8002/mcp",
            )
        )
    ],
)

