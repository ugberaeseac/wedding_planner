from langchain.agents import AgentState


class WeddingState(AgentState, total=False):
    """ custom state for each potential wedding couple """
    couple_names: list[str]
    wedding_date: str
    origin: str
    wedding_location: str
    guest_count: int
    budget: float
    budget_breakdown: dict
    remaining_budget: float
    currency: str
    genre: str
    venue_preferences: dict
    venue_recommendations: list[dict]
    travel_preferences: dict
    travel_recommendations: list[dict]
    menu_preferences: dict
    catering_recommendations: list[dict]
    music_preferences: dict
    playlist_recommendations: list[dict]