from langchain.tools import tool, ToolRuntime
from langchain.messages import HumanMessage, ToolMessage
from langgraph.types import Command
from wedding_planner.sub_agents.chef_agent import chef_agent
from wedding_planner.sub_agents.playlist_agent import playlist_agent
from wedding_planner.sub_agents.travel_agent import travel_agent
from wedding_planner.sub_agents.venue_agent import venue_agent



@tool
def update_state(
    runtime: ToolRuntime,
    origin: str | None = None,
    wedding_location: str | None = None,
    wedding_date: str | None = None,
    guest_count: int | None = None,
    budget: float | None = None,
    genre: str | None = None,
    budget_breakdown: dict | None = None,
    remaining_budget: float | None = None,
) -> Command:
    """ updates the state when they've reveal it  """
    update_state = dict()
    for key, value in {
        "origin": origin,
        "wedding_location": wedding_location,
        "wedding_date": wedding_date,
        "guest_count": guest_count,
        "budget": budget,
        "genre": genre,
        "budget_breakdown": budget_breakdown,
        "remaining_budget": remaining_budget,
    }.items():
        if value is not None:
            update_state[key] = value
    
    return Command(update={
        **update_state,
        'messages': [ToolMessage('successfully updated state', tool_call_id=runtime.tool_call_id)]
    })


@tool
def allocate_budget(total_budget: float, currency: str, allocations: dict) -> dict:
    """ Allocate the total wedding budget across expense categories """
    total_allocated = sum(allocations.values())
    if total_allocated > total_budget:
        return {
            'error': 'Budget allocation exceeds total budget',
            'total_budget': total_budget,
            'total_allocated': total_allocated,
            'excess': total_allocated - total_budget
        }
    return {
        'total_budget': total_budget,
        'currency': currency,
        'budget_breakdown': allocations,
        'total_allocated': total_allocated,
        'remaining_budget': total_budget - total_allocated
    }


@tool
def search_playlists(runtime: ToolRuntime) -> str:
    """ playlist agents compile the perfect playlist for the given genre """
    genre = runtime.state.get('genre')
    if not genre:
        return 'Please provide a music genre'
    query = f'Find {genre} music tracks suitable for wedding playlist'
    response = playlist_agent.invoke({
        'messages': [HumanMessage(content=query)]
    })
    return response['messages'][-1].content

@tool
async def search_flights(runtime: ToolRuntime) -> str:
    """ Travel agent searches for flights to the wedding location """
    origin = runtime.state.get('origin')
    wedding_location = runtime.state.get('wedding_location')
    if not wedding_location:
        return 'Please provide the wedding location'
        
    wedding_date = runtime.state.get('wedding_date')
    query = f'Find flights from {origin} to {wedding_location} on or before {wedding_date}'
    response = await travel_agent.ainvoke({
        'messages': [HumanMessage(content=query)]
    })
    return response['messages'][-1].content


@tool
def search_venues(runtime: ToolRuntime) -> str:
    """ 
    Venue agent searches and chooses the best venue at the wedding location
    for the wedding capacity
    """
    wedding_location = runtime.state.get('wedding_location')
    if not wedding_location:
        return 'Please provide the wedding location'
    capacity = runtime.state.get('guest_count')
    query = f'Find wedding venues in {wedding_location} for {capacity} number of guests'
    response = venue_agent.invoke({
        'messages': [HumanMessage(content=query)]
    })
    return response['messages'][-1].content


@tool
def search_venue_caterers(runtime: ToolRuntime) -> str:
    """  
    Chef agent searches for catering businesses in the wedding location
    and returns a shortlist of relevant caterers
    """
    wedding_location = runtime.state.get('wedding_location')
    if not wedding_location:
        return 'Please provide the wedding location'

    capacity = runtime.state.get('guest_count')
    budget = runtime.state.get('budget')
    currency = runtime.state.get('currency')
    preferences = runtime.state.get('menu_preferences')

    query = f""" Find Wedding catering businesses in {wedding_location}, Nigeria.

        Event details:
        - Guest count: {capacity}
        - Catering budget: {budget} {currency}
        - Menu preferences: {preferences}

        Find caterers whose services are suitable for this event.
        Include their specialities, services, contact information
        and pricing where publicly available.

    """
    response = chef_agent.invoke({
        'messages': [HumanMessage(content=query)]
    })
    return response['messages'][-1].content