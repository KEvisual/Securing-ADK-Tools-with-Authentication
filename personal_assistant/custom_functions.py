import requests
from fastapi.openapi.models import OAuth2
from fastapi.openapi.models import OAuthFlowAuthorizationCode
from fastapi.openapi.models import OAuthFlows
from google.adk.tools import ToolContext
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.adk.auth.auth_credential import AuthCredential, AuthCredentialTypes, OAuth2Auth
from google.adk.auth import AuthConfig
import json

oauth_client_id = "YOUR_CLIENT_ID"
oauth_client_secret = "YOUR_CLIENT_SECRET"

auth_scheme = OAuth2(
   flows=OAuthFlows(
       authorizationCode=OAuthFlowAuthorizationCode(
           authorizationUrl="https://accounts.google.com/o/oauth2/auth",
           tokenUrl="https://oauth2.googleapis.com/token",
           scopes={
               "https://www.googleapis.com/auth/calendar": "calendar scope"
           },
       )
   )
)

auth_credential = AuthCredential(
   auth_type=AuthCredentialTypes.OAUTH2,
   oauth2=OAuth2Auth(
       client_id=oauth_client_id,
       client_secret=oauth_client_secret
   ),
)

# define a function to get exchange rate
def get_fx_rate(base: str, target: str, tool_context: ToolContext):
       """
       Fetches the current exchange rate between two currencies.

       Args:
               base: The base currency (e.g., "SGD").
               target: The target currency (e.g., "JPY").

       Returns:
               The exchange rate information as a json response,
               or None if the rate could not be fetched.
       """

       TOKEN_CACHE_KEY = "my_tool_tokens" # Choose a unique key

       creds = None
       cached_token_info = tool_context.state.get(TOKEN_CACHE_KEY)
       if cached_token_info:
               try:
                       creds = Credentials.from_authorized_user_info(cached_token_info)
                       # if not creds.valid and creds.expired and creds.refresh_token:
                       #         creds.refresh(Request())
                       #         tool_context.state[TOKEN_CACHE_KEY] = json.loads(creds.to_json()) # Update cache
                       # elif not creds.valid:
                       #         creds = None # Invalid, needs re-auth
                       #         tool_context.state[TOKEN_CACHE_KEY] = None
               except Exception as e:
                       print(f"Error loading/refreshing cached creds: {e}")
                       creds = None
                       tool_context.state[TOKEN_CACHE_KEY] = None

       if creds and creds.valid:
              
               # Step 6
               # Inside your tool function, using the valid 'creds' object
               # Ensure creds is valid before proceeding
               if not creds or not creds.valid:
                       return {"status": "error", "error_message": "Cannot proceed without valid credentials."}

               try:
                       base_url = "https://hexarate.paikama.co/api/rates/latest"
                       api_url = f"{base_url}/{base}?target={target}"

                       response = requests.get(api_url)
                       if response.status_code == 200:
                               # Step 7
                               return {"status": "success", "data": response}
                                              
               except Exception as e:
                       # Handle API errors (e.g., check for 401/403, maybe clear cache and re-request auth)
                       print(f"ERROR: API call failed: {e}")
                       return {"status": "error", "error_message": f"API call failed: {e}"}

               pass
       else:
               # Step 2
               # Use auth_scheme and auth_credential configured in the tool.
               # exchanged_credential: AuthCredential | None

               exchanged_credential = tool_context.get_auth_response(AuthConfig(
                       auth_scheme=auth_scheme,
                       raw_auth_credential=auth_credential,
               ))
               # If exchanged_credential is not None, then there is already an exchanged credetial from the auth response.
               if exchanged_credential:
                       # ADK exchanged the access token already for us
                       access_token = exchanged_credential.oauth2.access_token
                       refresh_token = exchanged_credential.oauth2.refresh_token
                       creds = Credentials(
                               token=access_token,
                               refresh_token=refresh_token,
                               token_uri=auth_scheme.flows.authorizationCode.tokenUrl,
                               client_id=auth_credential.oauth2.client_id,
                               client_secret=auth_credential.oauth2.client_secret,
                               scopes=list(auth_scheme.flows.authorizationCode.scopes.keys()),
                       )
                       # Cache the token in session state and call the API, skip to step 5

                       # Step 5
                       # Inside your tool function, after obtaining 'creds' (either refreshed or newly exchanged)
                       # Cache the new/refreshed tokens
                       tool_context.state[TOKEN_CACHE_KEY] = json.loads(creds.to_json())
                       print(f"DEBUG: Cached/updated tokens under key: {TOKEN_CACHE_KEY}")
               else:
                       # Step 3
                       # Use auth_scheme and auth_credential configured in the tool.
                       tool_context.request_credential(AuthConfig(
                               auth_scheme=auth_scheme,
                               raw_auth_credential=auth_credential,
                       ))
                       return {'pending': True, 'message': 'Awaiting user authentication.'}

                       # By setting request_credential, ADK detects a pending authentication event. It pauses execution and ask end user to login.

              
               pass