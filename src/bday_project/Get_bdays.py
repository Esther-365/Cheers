# iCloud has no official public API — CalDAV is the only protocol it exposes
# for third-party access to Calendar data. The `caldav` library is a third-party
# (not Apple-built) client that correctly implements that protocol. https://caldav.readthedocs.io/v3.1.0/
import caldav
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import timedelta, date
import logging

load_dotenv(Path(__file__).parent.parent.parent/".env")
logger = logging.getLogger(__name__)
app_name = os.getenv("name")
app_password = os.getenv("password")
today = date.today()
tomorrow = today + timedelta(days=1)
url = "https://caldav.icloud.com/"


with caldav.DAVClient(url, username=app_name, password=app_password) as client:
    principal = client.principal()
    calendars = principal.calendars()
    #for cal in calendars:
    #    print(f"Calendar: {cal.get_display_name()}")

    home_calendar = next((cal for cal in calendars if cal.get_display_name() == "Home"), None) #next returns the first item in the iterator that matches the condition, or None if no match is found
    bday_events = home_calendar.search(event = True, start = today, end = tomorrow, expand=True)
    # event=True -> only return actual calendar events (skip to-dos, journals, etc.)
    # expand=True -> resolve recurring events (yearly birthdays) into their actual
    # occurrence date for the searched range, instead of just the original master record
    bday_names = []
    if bday_events:
        for i in range(len(bday_events)):
            components = bday_events[i].get_icalendar_component() #Gets the iCalendar component of the event at index i
            special_person = components["SUMMARY"].replace(" birthday", "").strip() # prints the summary/name of the event at index i
            if special_person.endswith("’s") or special_person.endswith("'s"):
                special_person = special_person[:-2].strip()
            
            bday_names.append(special_person)

