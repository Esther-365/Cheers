import sys, os
import datetime
import mysql.connector as mc
import logging
import requests
from pathlib import Path 
from dotenv import load_dotenv


load_dotenv(".env")
logger = logging.getLogger(__name__)
LOG_FILE = Path(__file__).resolve().parent / "logbook.log"
logging.basicConfig(
    filename=LOG_FILE, 
    level=logging.INFO, 
    encoding='utf-8',
    format='%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
)
#format - Timestamp - Logger Name - Log Level - Filename:Line Number - Message 

import Get_bdays, gui, ignorer
import Get_contacts

no_db_number = []
db_host = os.getenv("db_host")
user_name = os.getenv("db_user")
pass_word = os.getenv("db_password")
data_base = os.getenv("db_database")
SKIP = object()  # Unique sentinel value to indicate skipping a person


def connect_db():
    try:
        mydb = mc.connect(
            host = db_host,
            user = user_name,
            password = pass_word,
            database = data_base
        )
    except mc.Error as error:
        logger.error(f"Error connecting to database: {error}")
        raise
    logger.info("Successfully connected to the database.")
    return mydb

def find_person_id(mydb, name):
    #Returns an id, None (not in the DB yet), or SKIP (picker cancelled).
    mycursor = mydb.cursor()
    sql = "SELECT id, Relationship FROM people WHERE Name = %s"
    val = (name,)
    mycursor.execute(sql,val)
    matches = mycursor.fetchall()
    mycursor.close()

    if not matches:
        logger.info(f"{name} not in the database yet") 
        return None
    if len(matches) == 1:
        logger.info(f"{name}: found in database (id={matches[0][0]})")
        return matches[0][0]

    logger.warning(f"{name}: {len(matches)} people share this name, asking user to choose")
    chosen = gui.resolve_duplicate(name, matches)
    if chosen is None:
        logger.warning(f"{name}: duplicate picker cancelled, skipping today")
        return SKIP
    logger.info(f"{name}: user chose id={chosen}")
    return chosen

def get_relationship_from_db(mydb, person_id):
    #This function retrieves the relationship data from the database.
    mycursor = mydb.cursor()
    sql = "SELECT Relationship FROM people WHERE ID = %s"
    val = (person_id,)
    mycursor.execute(sql, val)
    relationship_result = mycursor.fetchone()
    mycursor.close()
    return relationship_result[0] if relationship_result else None

def store_relationship(mydb, name, relationship):
    #This function stores the relationship data in the database.
    if not (name and relationship):
        logger.warning(f"No relationship stored for {name} because either name or relationship is missing.")
        return None

    try:
        mycursor = mydb.cursor()
        sql = "INSERT INTO people (Name,Relationship) VALUES (%s, %s)"
        val = (name,relationship)
        mycursor.execute(sql,val)
        mydb.commit()
        person_id = mycursor.lastrowid  # Get the ID of the newly inserted row
        mycursor.close()
        logger.info(f"Created id {person_id} for {name}")
        return person_id 
    except mc.Error as error:
        #create a log book for all errors
        logger.error(f"Error from store_relationship: {error}") 
        return None

def get_message(special_person, relationship):
    #gets the message from API call
    pass

def text_message(phone, message):

    #This function sends a text message to the specified phone number with the given message.
    pass

def get_stored_number(mydb, person_id):
    # Returns None both when there's no row.
    mycursor = mydb.cursor()
    sql = "SELECT PhoneNumber FROM Contacts WHERE person_id = %s"
    val = (person_id,)
    mycursor.execute(sql, val)
    row = mycursor.fetchone()
    mycursor.close()
    return row[0] if row else None #returns phone number or None if no result

def store_number(mydb,person_id, phone_number):
    #This function stores the phone number in the database.
    #I used id  instead of name because name isn't unique
    try:
        mycursor = mydb.cursor()
        today = datetime.date.today()
        sql = "INSERT INTO contacts(person_id,PhoneNumber,last_updated) VALUES (%s,%s,%s)" \
            "ON DUPLICATE KEY UPDATE PhoneNumber = VALUES(PhoneNumber), last_updated = VALUES(last_updated)"
        val = (person_id,phone_number,today) 
        mycursor.execute(sql,val)
        mydb.commit()
        mycursor.close()
        logger.info(f"Stored phone number for ID{person_id}, {phone_number[-4:]}")
    except mc.Error as error:
        logger.error(f"Could not store phone number for ID{person_id}: {error}")

def notify_me(name):
    nfty_address = os.getenv("NTFY_ADDRESS")
    data = f"Error occured storing number for {name}"
    header = {"Title": "Failed process", "Priority": "urgent", "Tags": "warning"}
    requests.post(nfty_address,data,headers=header)

def main():
    bday_list = Get_bdays.bday_names
    if not bday_list:
        logger.info("No birthdays today. Exiting the program.")
        sys.exit()

    logger.info(f"Birthdays today: {len(bday_list)}")
    #Still want to wish them?
    ignore_bool = ignorer.toast_message(bday_list) #A sorted dict, all True's at the front
    orig_len = len(bday_list)
    for ki,va in ignore_bool.items():
        if not va: 
            bday_list.remove(ki) 
    logger.info(f"Skipped {orig_len - len(bday_list)} birthdays")


    mydb = connect_db()  # Connect to the database once at the beginning
    relationship_dict = {} #{ID: (phone number,relationship)}

    try:
        stored_name = {} #name: id 
        gui_list = []  # names needing popup
        for n in bday_list:
            person_id = find_person_id(mydb, n)
            if person_id is SKIP:
                continue  # Skip this person for today
            if person_id is None:
                gui_list.append(n)  # Needs GUI popup
            else:
                stored_name[n] = person_id

        if gui_list:
            result = gui.run_gui(gui_list) # Returns a dict of {name: relationship}
            for n, r in result.items():
                person_id = store_relationship(mydb, n, r)
                if person_id is not None:
                    stored_name[n] = person_id


        stored_number = {} #name: number
        number_lookup = [] #Tuple: (name,person_id)
        for name, person_id in stored_name.items():
            number = get_stored_number(mydb, person_id)
            if number:
                stored_number[name] = number
            else:
                number_lookup.append((name,person_id))

        if number_lookup:
            Get_contacts.warmup() #This function is called to ensure that the Google API is ready for use.
            for name, person_id in number_lookup:
                logger.info(f"Looking up number for {name} (ID {person_id})")
                number = Get_contacts.get_contacts(name)
                if number and store_number(mydb, person_id, number):
                    stored_number[name] = number
                elif number is None:
                    logger.warning(f"No number found for {name} (ID {person_id})")
                else:
                    # TODO : Notify me
                    notify_me(name) 
                    #logger.error(f"Failed to store number for {name} (ID {person_id}).")

        #Get message
        #message = get_message(name, relationship) #Gets the message to be sent based on the relationship data.
        
        #Send text
        #text_message(phone_number, message) #Sends the text message to the specified phone number with the generated message.

    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")

    finally:
        mydb.close()

if __name__ == "__main__":
    main()