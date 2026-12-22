# Cheers
Cheers is a desktop application that sends personal AI-generated birthday wishes to my contact list on their birthdays. 

With the use of ICloud calendar it gets people's birthday on each day. Gets their contacts from google contacts and sends then a message using twillio. 

Check [pyproject.toml](pyproject.toml) for package installed and their versions.

# To Install
```
git clone https://github.com/Esther-365/Cheers
cd Cheers
poetry install 
```
Create a database and run this schema
```
CREATE TABLE people (
    id INT PRIMARY KEY AUTO_INCREMENT,
    Name VARCHAR(50) NOT NULL,
    Relationship TEXT NOT NULL
);

CREATE TABLE PhoneNumbers (
    person_id INT PRIMARY KEY,
    PhoneNumber VARCHAR(20) NOT NULL,
    last_updated DATE NOT NULL,
    FOREIGN KEY (person_id) REFERENCES people(id)
);
```
and a .env file in your project root:
```
db_host=localhost
db_user=your_mysql_user
db_password=your_mysql_password
db_database=your_database_name

ICLOUD_USERNAME=you@icloud.com
ICLOUD_APP_PASSWORD=xxxx-xxxx-xxxx-xxxx

ANTHROPIC_API_KEY=your_key
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_FROM_NUMBER=+XXXXXXXXXXX
```
Finally use Window task scheduler or mac launchd to run the program daily.