import os.path
import time
import unicodedata
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials #Needed to store the credentials after the first time the user authorizes the app
from google_auth_oauthlib.flow import InstalledAppFlow #Needed to get the authorization from the user for the first time
from googleapiclient.discovery import build #Needed to build the service object to interact with the Google API
from googleapiclient.errors import HttpError #Needed to handle errors from the Google API
from pathlib import Path
import logging

#C:\python_projects\bday_project\.venv\Scripts\python.exe
logger = logging.getLogger(__name__)
PROJECT_DIR = Path(__file__).parent / "ggl_auth"
SCOPES = ["https://www.googleapis.com/auth/contacts.readonly"]
creds = None
file_path = PROJECT_DIR / "token.json"
if file_path.exists():
    creds = Credentials.from_authorized_user_file(file_path, SCOPES)

if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          PROJECT_DIR/"credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open(file_path, "w") as token:
      token.write(creds.to_json()) 

service = build("people", "v1", credentials=creds)
def normalize(text):
    # split accents off letters, then drop the accent marks
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    if text.endswith("'s"):
        text = text[:-2]  # Remove possessive "'s"
    # keep only letters, digits, and whitespace (drops emoji, apostrophes, punctuation)
    text = "".join(c for c in text if c.isalnum() or c.isspace())
    # lowercase and collapse extra spaces
    return " ".join(text.casefold().split())

def pick_number(person):
    numbers = person.get("phoneNumbers", [])
    if not numbers:
        return None
    # prefer a mobile number, otherwise take the first one listed
    chosen = next((n for n in numbers if n.get("type", "").lower() == "mobile"), numbers[0])
    # canonicalForm is the standardized +1... format, which Twilio wants
    return chosen.get("canonicalForm") or chosen.get("value")

def warmup():
    try: 
        service.people().searchContacts(query="", readMask="names,phoneNumbers").execute()
        time.sleep(5)

    except Exception as e:
        print(f"An error occurred: {e}")

def get_contacts(name):
    target = normalize(name)
    try:
        response = service.people().searchContacts(query=name, readMask="names,phoneNumbers").execute()    
    except HttpError as e:
        print(f"An error occurred: {e}")
        return None

    exact, prefix = {}, {}
    contacts = response.get("results", [])
    for contact in contacts:
        person = contact.get("person", {})
        key = person.get("resourceName") #resourceName is google's unique ID for a contact
        oruko = person.get("names", [])#A list of dicts containing metadata about the contact
        display_names = [normalize(n.get("displayName", "")) for n in oruko]#loops over names in contact dict and adds to display_names
        if target in display_names:
            exact[key] = person
        elif any(d.startswith(target) for d in display_names):
            prefix[key] = person

    pool = exact or prefix
    if len(pool) == 0:
        print(f"No contact found for {name}")
        return None
    if len(pool) > 1:
        print(f"Ambiguous: {len(pool)} contacts match {name}")
        return None
    return pick_number(next(iter(pool.values())))


def run_names(names):
    number = [get_contacts(name) for name in names]
    return number

#print(get_contacts("Test's"))
