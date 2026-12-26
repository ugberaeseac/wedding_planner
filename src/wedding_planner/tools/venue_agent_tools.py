from dotenv import load_dotenv
from langchain.tools import tool
from tavily import TavilyClient
from typing import Dict, Any


load_dotenv()
tavily_client = TavilyClient()


@tool
def web_search(query: str) -> Dict[str, Any]:
    """ search the web for information """
    return tavily_client.search(query)