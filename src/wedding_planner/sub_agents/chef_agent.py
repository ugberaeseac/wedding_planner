from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from wedding_planner.tools.chef_agent_tools import search_caterers, estimate_food_quantities
from wedding_planner.prompt import chef_agent_system_prompt


load_dotenv()


model = init_chat_model(model='google_genai:gemini-3.5-flash-lite')

chef_agent = create_agent(
    model=model,
    tools=[search_caterers, estimate_food_quantities],
    system_prompt=chef_agent_system_prompt
)