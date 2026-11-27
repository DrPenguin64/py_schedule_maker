'''
'''
import sys
import os
import msvcrt
import time

from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

import json

import USER_SETTINGS
from CMD_MENU import menu, printType, printWait

#To be loaded...
USER_SETTINGS = None #from json
credentials_PATH = ""
token_PATH = ""

def connect_gcal(credentials_PATH, token_PATH):

    SCOPES = ['https://www.googleapis.com/auth/calendar']
    creds = None

    # FIRST: Check for existing token
    if os.path.exists(token_PATH):
        print("Found token.json. Loading...")
        creds = Credentials.from_authorized_user_file(
            token_PATH, SCOPES
        )
    else:
        print("No token.json found.")

    # SECOND: Refresh if expired
    if creds and creds.expired and creds.refresh_token:
        print("Refreshing token...")
        creds.refresh(Request())

    # THIRD: Only authenticate if necessary
    if not creds or not creds.valid:
        print("Authentication required. Opening browser...")

        flow = InstalledAppFlow.from_client_secrets_file(
            str(credentials_PATH), SCOPES
        )
        creds = flow.run_local_server(port=0)

    # FOURTH: Save token
    with open(token_PATH, 'w') as token:
        token.write(creds.to_json())

    print("Google Calendar connected!")

    return build('calendar', 'v3', credentials=creds)

def LOAD_CONFIG():
    global credentials_PATH
    global token_PATH
    print("Reading config.json...")
    with open("config.json", "r") as file:
        config = json.load(file)
    credentials_PATH = config["credentials_path"]
    token_PATH = config["token_path"]
    print("Done.")

def LOAD_SETTINGS():
    global USER_SETTINGS
    print("Reading user_settings.json...")
    with open("user_settings.json", "r") as file:
        USER_SETTINGS = json.load(file)["user_settings"]

    for entry in USER_SETTINGS:
        print(entry)
    print("Done.")

# Load config
LOAD_CONFIG()
LOAD_SETTINGS() # custom user settings, such as day start, banned days,etc



USE_GCAL_INTEGRATION = True

# LOAD SETTINGS

print("\n"*2)
printType("Welcome to Reclaim.py")
printType("Would you like to connect your Google Calendar?")
choice = menu(["Yes", "No"], 1)
if (choice == 0): #yes
    print("Please go to https://console.cloud.google.com/apis and set up the Google Calendar API")
    print("Download your client_secret.json, save it as credentials.json inside the folder you downloaded this app to")
    input()
    print("Looking for GCal credentials.json...")

else:
    pass
print("Selected:", choice)

# Run method
service = connect_gcal(credentials_PATH, token_PATH)

# TEST GCAL CONNECTION
from datetime import datetime


try:
    events_result = service.events().list(
        calendarId='primary',
        timeMin=datetime.now().astimezone().isoformat(),
        maxResults=100,
        singleEvents=True,
        orderBy='startTime'
    ).execute()

    events = events_result.get('items', [])

    print("Successfully connected to Google Calendar!")
    print(f"Found {len(events)} upcoming events:\n")

    for event in events:
        summary = event.get('summary', 'Untitled Event')
        start = event['start'].get(
            'dateTime',
            event['start'].get('date')
        )

        print(f"{start} - {summary}")

except Exception as e:
    print("Google Calendar connection failed:")
    print(e)

print("\n"*6)
# Get commands
# i.e. habit list, habit add
KNOWN_Commands = ["help", "habit", "task", "settings", "start server", "reload gcal"]
print("Input command.")
while True:
    print("> ", end="")
    last_input = input().lower()
    if not last_input.split(" ")[0] in KNOWN_Commands and (not last_input in KNOWN_Commands):
        printType("Error: unknown command.")
    elif last_input.split(" ")[0] == "help":

        if len(last_input.split(" ")) > 1 and last_input.split(" ")[1] in KNOWN_Commands:
            if last_input.split(" ")[1] == "habit": # we should probably have web interface for this tbh
                print("Available commands:")
                print("habit add [habit] [min_session_len] (max_session_len)")
                print("habit del [habit]")
                print("habit clearAll")
                print("habit set [habitname] [property] [value]")
        else:
            print("Available commands:")
            time.sleep(0.3)
            for _cmd in KNOWN_Commands:
                print(_cmd)
                time.sleep(0.01)
            time.sleep(0.6)
    elif last_input.split(" ")[0] == "settings":
        _SETTINGS_ = ['']
        printType("Which setting would you like to edit?")
        choice = menu( list(USER_SETTINGS.keys()) + ["BACK"])
        if choice[1] == "BACK":
            print() # newline
        else:
            new_value = input("Input new value: ")
            # basic type check validation
            if ( type(USER_SETTINGS[choice[1]]) == type(new_value) ): # all good
                USER_SETTINGS[choice[1]] = new_value
                # save json
                with open("user_settings.json", "w") as file:
                    json.dump({"user_settings": USER_SETTINGS}, file, indent=4)
                print("user_settings.json saved.")
            else:
                print(f"Error: expected type for {choice[1]} is {str( type(choice[1]) ) } ")
    elif last_input == "start server":
        printType("Starting local server...")
        #todo