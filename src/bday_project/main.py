import Get_bdays, gui, ignorer
import Get_contacts
import sys, os
import mysql.connector as mc
from dotenv import load_dotenv


load_dotenv(".env")
bday_list = Get_bdays.bday_names
relationship_dict = {} #{name: (phone number,relationship)}
no_db_number = []
db_host = os.getenv("db_host")
user_name = os.getenv("db_user")
pass_word = os.getenv("db_password")
data_base = os.getenv("db_database")

mydb = mc.connect(
    host = db_host,
    user = user_name,
    password = pass_word,
    database = data_base
)
mycursor = mydb.cursor()

if not bday_list:
    sys.exit()
Get_contacts.warmup() #This function is called to ensure that the Google API is ready for use.

def is_relationsip_stored(special_person):
    #Checks the database for this name, handling zero, one, or multiple matches.
    sql = "SELECT id, Relationship FROM people WHERE Name = %s"
    mycursor.execute(sql, (special_person,))
    matches = mycursor.fetchall()

    if not matches:
        return None  # no match at all -> needs the GUI popup

    #If stored, return the person id.
    if len(matches) == 1:
        person_id, relationship = matches[0] 
        return person_id  # single match, no ambiguity

    # multiple matches -> disambiguate
    chosen_id = gui.resolve_duplicate(special_person, matches)
    return chosen_id

def get_relationship_from_db(person_id):
    #This function retrieves the relationship data from the database.
    sql = "SELECT Relationship FROM people WHERE ID = %s"
    val = (person_id,)
    mycursor.execute(sql, val)
    relationship_result = mycursor.fetchall()
    return relationship_result[0]

def store_relationship(special_person, relationship):
    #This function stores the relationship data in the database.
    try:
        sql = "INSERT INTO people (Name,Relationship) VALUES (%s, %s)"
        val = (special_person,relationship)
        mycursor.execute(sql,val)
        mydb.commit()
    except mc.Error as error:
        #create a log book for all errors
        print(error)

def get_message(special_person, relationship):
    #gets the message from API call
    pass

def text_message(phone, message):
    #This function sends a text message to the specified phone number with the given message.
    pass

def is_number_store(person_id):
    #This checks if the person number is stored and then retrieves it
    sql = f"SELECT phone_number from contacts WHERE ID = {person_id}"
    mycursor.execute(sql)
    phone_number = mycursor.fetchone() #returns tuple or None if no result
    return phone_number[0] if phone_number else None

if __name__ == "__main__":
    ignore_bool = ignorer.toast_message(bday_list) #A sorted dict, all True's at the front
    for ki,va in ignore_bool.items():
        if not va:
            bday_list.remove(ki) 

    gui_list = bday_list.copy()  # Create a copy of bday_list to iterate over
    
    for i in bday_list:
        output_id = is_relationsip_stored(i)
        if output_id:
            number = is_number_store(output_id)
            if number:
                #Get the relationship and number from the database and store it
                relationship_dict[i] = (number,get_relationship_from_db(output_id)) 
            else:
                no_db_number.append(i)            
            gui_list.remove(i) #Removes the birthday from the list if the relationship is already stored.

    
    if gui_list:
        result = gui.run_gui(gui_list)
        for k,v in result.items():
            #name,relationship
            store_relationship(k, v) #Stores the relationship data in the database.
            #if relationship is not stored, number is not stored, so we need to get number from phone contact list 
            #We need to get phone number for this name and store it in relationship_dict
            
            relationship_dict[i] = v 


    

    #message = get_message(name, relationship) #Gets the message to be sent based on the relationship data.
    #phone_number = 1234567890 #Placeholder for the phone number, will update later when the database is implemented.
    #text_message(phone_number, message) #Sends the text message to the specified phone number with the generated message.