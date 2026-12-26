from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from wedding_planner.mcp_servers.travel_mcp import get_flight_tools
from wedding_planner.prompt import travel_agent_system_prompt
import asyncio


load_dotenv()


model = init_chat_model(model='google_genai:gemini-3.1-flash-lite')
tool = asyncio.run(get_flight_tools())

travel_agent = create_agent(
    model=model,
    tools=tool,
    system_prompt=travel_agent_system_prompt,
)