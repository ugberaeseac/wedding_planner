from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from wedding_planner.tools.playlist_agent_tools import query_playlist
from wedding_planner.prompt import playlist_agent_system_prompt



load_dotenv()


model = init_chat_model(model='google_genai:gemini-3.1-flash-lite')

playlist_agent = create_agent(
    model=model,
    tools=[query_playlist],
    system_prompt=playlist_agent_system_prompt,
)