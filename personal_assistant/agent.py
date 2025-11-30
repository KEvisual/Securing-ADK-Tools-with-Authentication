from google.adk.agents.llm_agent import Agent
from google.adk.tools import FunctionTool
from google.adk.tools.google_api_tool import CalendarToolset

from .custom_functions import get_fx_rate

oauth_client_id = "<put-your-client-id>"
oauth_client_secret = "<put-your-client-secret>"

calendar_toolset = CalendarToolset(
   client_id=oauth_client_id,
   client_secret=oauth_client_secret,
)
root_agent = Agent(
   model='gemini-2.5-flash',
   name='root_agent',
   description='A helpful assistant for user questions.',
   instruction='Answer user questions to the best of your knowledge',
   tools=[FunctionTool(get_fx_rate), calendar_toolset],
)