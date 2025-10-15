import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from django.conf import settings


class GoogleCalendarService:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        creds = service_account.Credentials.from_service_account_file(
            settings.GOOGLE_SERVICE_ACCOUNT_JSON,
            scopes=["https://www.googleapis.com/auth/calendar"],
        )
        self.service = build("calendar", "v3", credentials=creds)
        self.calendar_id = settings.GOOGLE_CALENDAR_ID

    def create_event(self, reservation):
        event = {
            "summary": f"Reserva: {reservation.vehicle.plate} - {reservation.driver.get_full_name()}",
            "description": reservation.purpose or "",
            "start": {
                "dateTime": reservation.start_time.isoformat(),
                "timeZone": "America/Sao_Paulo",
            },
            "end": {
                "dateTime": reservation.end_time.isoformat(),
                "timeZone": "America/Sao_Paulo",
            },
        }
        created_event = (
            self.service.events()
            .insert(calendarId=self.calendar_id, body=event)
            .execute()
        )
        return created_event.get("id")

    def update_event(self, event_id, reservation):
        event = (
            self.service.events()
            .get(calendarId=self.calendar_id, eventId=event_id)
            .execute()
        )
        event["summary"] = (
            f"Reserva: {reservation.vehicle.plate} - {reservation.driver.get_full_name()}"
        )
        event["description"] = reservation.purpose or ""
        event["start"]["dateTime"] = reservation.start_time.isoformat()
        event["end"]["dateTime"] = reservation.end_time.isoformat()

        updated_event = (
            self.service.events()
            .update(calendarId=self.calendar_id, eventId=event_id, body=event)
            .execute()
        )
        return updated_event.get("id")

    def delete_event(self, event_id):
        self.service.events().delete(
            calendarId=self.calendar_id, eventId=event_id
        ).execute()
