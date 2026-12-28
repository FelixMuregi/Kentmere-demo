from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
sessions = {}

FLOWS = {
    "1": ("Stay / Rooms", ["Check-in date?", "How many guests?", "Your name?", "Your phone number?"]),
    "2": ("Dining / Mbuzi Package", ["What date?", "How many people?", "Your name?", "Your phone number?"]),
    "3": ("Activities", ["Which activity: zipline, horse riding, archery, spa or pool?",
                         "What date and time?", "How many people?", "Your name?", "Your phone number?"]),
    "4": ("Event Booking", ["Event type?", "What date?", "How many guests?", "Your name?", "Your phone number?"]),
}
HANDOFF = ["complaint", "refund", "discount", "mpesa", "m-pesa", "manager"]
MENU = "Karibu Kentmere Club (DEMO). Reply:\n1 Stay\n2 Dining / Mbuzi\n3 Activities\n4 Event\n5 Reception"

class Chat(BaseModel):
    session_id: str
    message: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(data: Chat):
    msg = data.message.strip()
    state = sessions.get(data.session_id)

    if any(word in msg.lower() for word in HANDOFF) or msg == "5":
        sessions.pop(data.session_id, None)
        return {"reply": "Let me connect you to reception. They will confirm before any payment."}

    if state is None:
        if msg not in FLOWS:
            if "price" in msg.lower() or "bei" in msg.lower():
                return {"reply": "Reception confirms exact prices by date and group size.\n\n" + MENU}
            return {"reply": MENU}
        service, questions = FLOWS[msg]
        sessions[data.session_id] = {"service": service, "questions": questions, "step": 0, "answers": []}
        return {"reply": questions[0]}

    state["answers"].append(msg)
    state["step"] += 1
    if state["step"] < len(state["questions"]):
        return {"reply": state["questions"][state["step"]]}

    print("NEW LEAD:", state["service"], state["answers"])
    sessions.pop(data.session_id, None)
    return {"reply": f"Asante. Your {state['service']} enquiry is sent to reception for confirmation."}
