from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from wedding_planner.tools.venue_agent_tools import web_search
from wedding_planner.prompt import venue_agent_system_prompt


load_dotenv()


model = init_chat_model(model='google_genai:gemini-3.5-flash-lite')

venue_agent = create_agent(
    model=model,
    tools=[web_search],
    system_prompt=venue_agent_system_prompt,
)