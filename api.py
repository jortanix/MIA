from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timedelta
from MIA_DB import init_db

app = FastAPI()
init_db()


class CommandRequest(BaseModel):
    text: str


class CalendarEvent(BaseModel):
    title: str
    start: datetime
    end: datetime


class CommandResponse(BaseModel):
    reply: str
    calendar_event: CalendarEvent | None = None


@app.post("/command", response_model=CommandResponse)
def handle_command(cmd: CommandRequest):
    text = cmd.text.lower().strip()

    # Exemple simple : si la phrase contient "rdv" on crée un event dans 1h
    if "rdv" in text or "rendez-vous" in text:
        now = datetime.now()
        start = now + timedelta(hours=1)
        end = start + timedelta(hours=1)
        event = CalendarEvent(
            title="Rendez-vous généré par Mia",
            start=start,
            end=end,
        )
        reply = (
            "Ok, je prépare un rendez-vous dans une heure. "
            "Ton app iOS peut l’ajouter au calendrier."
        )
        return CommandResponse(reply=reply, calendar_event=event)

    # Default: pas d’event, juste une réponse
    reply = "Je n'ai pas détecté d'événement calendrier dans cette commande."
    return CommandResponse(reply=reply, calendar_event=None)
