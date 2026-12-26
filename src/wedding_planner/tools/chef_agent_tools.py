from dotenv import load_dotenv
from langchain.tools import tool
from tavily import TavilyClient
from typing import Dict, Any


load_dotenv()
tavily_client = TavilyClient()


@tool
def search_caterers(query: str) -> Dict[str, Any]:
    """ Search for catering businesses in the wedding location """
    return tavily_client.search(query)


@tool
def estimate_food_quantities(guest_count: int, portions_per_guest: float = 1.0) -> float:
    """ Estimate the number of food portions needed  """
    return guest_count * portions_per_guest