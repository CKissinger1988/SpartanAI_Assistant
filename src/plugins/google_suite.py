import os
import json
import pickle
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from langchain.tools import tool

class GoogleAuthManager:
    """Manages Google OAuth2 credentials and service building."""
    SCOPES = [
        'https://www.googleapis.com/auth/drive',
        'https://www.googleapis.com/auth/gmail.send',
        'https://www.googleapis.com/auth/calendar',
        'https://www.googleapis.com/auth/spreadsheets'
    ]

    def __init__(self):
        self.config_dir = os.path.expanduser("~/.spartanai/google")
        os.makedirs(self.config_dir, exist_ok=True)
        self.creds_file = os.path.join(self.config_dir, 'credentials.json')
        self.token_file = os.path.join(self.config_dir, 'token.pickle')

    def get_credentials(self):
        creds = None
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.creds_file):
                    raise FileNotFoundError(f"Google credentials.json not found at {self.creds_file}. Please download it from Google Cloud Console.")
                
                flow = InstalledAppFlow.from_client_secrets_file(self.creds_file, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)
        return creds

    def build_service(self, service_name, version):
        creds = self.get_credentials()
        return build(service_name, version, credentials=creds)

@tool
def interact_google_service(service: str, action: str, data: str = "") -> str:
    """Interact with Google Products (Drive, Gmail, Calendar, Sheets) in production.
    Requires 'credentials.json' in ~/.spartanai/google/.
    Actions: 'list_files', 'send_email', 'get_events', 'create_sheet'."""
    
    auth = GoogleAuthManager()
    try:
        if service.lower() == "drive":
            drive = auth.build_service('drive', 'v3')
            if action == "list_files":
                results = drive.files().list(pageSize=10, fields="nextPageToken, files(id, name)").execute()
                items = results.get('files', [])
                return "Files:\n" + "\n".join([f"{i['name']} ({i['id']})" for i in items])
        
        if service.lower() == "gmail":
            gmail = auth.build_service('gmail', 'v1')
            if action == "send_email":
                import base64
                from email.mime.text import MIMEText
                try:
                    params = json.loads(data) if data else {}
                    message = MIMEText(params.get("body", ""))
                    message['to'] = params.get("to", "")
                    message['subject'] = params.get("subject", "No Subject")
                    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
                    sent = gmail.users().messages().send(userId='me', body={'raw': raw}).execute()
                    return f"Email sent successfully. ID: {sent['id']}"
                except Exception as e:
                    return f"Gmail Error: {str(e)}"
                
        if service.lower() == "calendar":
            cal = auth.build_service('calendar', 'v3')
            if action == "get_events":
                from datetime import datetime
                now = datetime.utcnow().isoformat() + 'Z'
                events_result = cal.events().list(calendarId='primary', timeMin=now, maxResults=10, singleEvents=True, orderBy='startTime').execute()
                events = events_result.get('items', [])
                return "Upcoming events:\n" + "\n".join([f"{e['summary']} ({e['start'].get('dateTime', e['start'].get('date'))})" for e in events])
            if action == "create_event":
                try:
                    params = json.loads(data) if data else {}
                    event = cal.events().insert(calendarId='primary', body=params).execute()
                    return f"Event created: {event.get('htmlLink')}"
                except Exception as e:
                    return f"Calendar Error: {str(e)}"
                    
        if service.lower() == "sheets":
            sheets = auth.build_service('sheets', 'v4')
            if action == "create_sheet":
                spreadsheet = {'properties': {'title': data or "New Spreadsheet"}}
                spreadsheet = sheets.spreadsheets().create(body=spreadsheet, fields='spreadsheetId').execute()
                return f"Spreadsheet created. ID: {spreadsheet.get('spreadsheetId')}"
    except Exception as e:
        return f"Google API Error: {str(e)}"

def get_google_suite_tools():
    return [interact_google_service]
