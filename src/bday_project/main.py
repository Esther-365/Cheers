import Get_bdays, gui, ignorer
import sys

bday_list = Get_bdays.bday_names
from_db = {}  # Dictionary to store relationships retrieved from the database

if not bday_list:
    sys.exit()

gui_list = bday_list.copy()  # Create a copy of bday_list to iterate over

def is_relationsip_stored(special_person):
    #This function checks if the relationship data has been stored in the database.
    return False #Returns False for now, will update later when the database is implemented.

def get_relationship_from_db(special_person):
    #This function retrieves the relationship data from the database.
    return "Relationship data from database" #Returns a placeholder string for now, will update later when the database is implemented.

def store_relationship(special_person, relationship):
    #This function stores the relationship data in the database.
    pass

def get_message(special_person, relationship):
    #gets the message from API call
    pass

def text_message(phone, message):
    #This function sends a text message to the specified phone number with the given message.
    pass

if __name__ == "__main__":
    ignore_bool = ignorer.toast_message()
    if not ignore_bool:
        sys.exit()

    for i in bday_list:
        if is_relationsip_stored(i):
            #Get the relationship data from the database and store it
            from_db[i] = get_relationship_from_db(i)
            gui_list.remove(i) #Removes the birthday from the list if the relationship is already stored.

    if gui_list:
        result = gui.run_gui(gui_list)
        for k,v in result.items():
            store_relationship(k, v) #Stores the relationship data in the database.

    from_db.update(result) #Updates the from_db dictionary with the new relationships obtained from the GUI.

    for key, value in from_db.items():
        message = get_message(key, value) #Gets the message to be sent based on the relationship data.
        phone_number = 1234567890 #Placeholder for the phone number, will update later when the database is implemented.
        text_message(phone_number, message) #Sends the text message to the specified phone number with the generated message.