from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain.messages import HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from wedding_planner.tools.root_agent_tools import search_playlists, search_flights, search_venues, search_venue_caterers, allocate_budget, update_state
from wedding_planner.state import WeddingState
from wedding_planner.prompt import root_agent_system_prompt
from pprint import pprint
from uuid import uuid4
import asyncio


load_dotenv()


async def graph():
    model = init_chat_model(model='google_genai:gemini-3.5-flash-lite')
    root_agent = create_agent(
        model=model,
        tools=[search_playlists, search_flights, search_venues, search_venue_caterers, allocate_budget, update_state],
        system_prompt=root_agent_system_prompt,
        state_schema=WeddingState,
        checkpointer=InMemorySaver(),
        middleware=[
            SummarizationMiddleware(
            model='google_genai:gemini-3.6-flash',
            trigger=('tokens', 4000),
            keep=('messages', 10)
            ),
        ]
    )

    return root_agent


async def run():

    root_agent = await graph()
    config = {
        'configurable': {
            'thread_id': str(uuid4())
        }
    }

    user_prompt = """
    We are Mr and Mrs Osakwe and we stay in Benin city
    and would want a wedding on December 28th, 2026 in 
    Port harcourt for 200 guests,  we prefer pop genre
    with a total budget of 10Million naira
    """
    response = await root_agent.ainvoke({
        'messages': [HumanMessage(content=user_prompt)]
    }, config=config)

    pprint(response["messages"][-1].content)


def main():
    asyncio.run(run())


if __name__ == '__main__':
    main()