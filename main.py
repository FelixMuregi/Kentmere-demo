from fastapi import FastAPI
from fastapi.responses import HTMLResponse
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

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
      body{font-family:Arial;margin:0;background:#ece5dd}
      #head{background:#075e54;color:white;padding:16px;font-weight:bold}
      #chat{padding:12px;height:70vh;overflow:auto}
      .msg{max-width:80%;padding:10px;border-radius:10px;margin:8px 0;white-space:pre-line}
      .bot{background:white}.me{background:#dcf8c6;margin-left:auto}
      #bar{display:flex;padding:10px;gap:8px}
      input{flex:1;padding:12px;border-radius:20px;border:1px solid #ccc}
      button{background:#075e54;color:white;border:0;padding:12px 18px;border-radius:20px}
    </style>
    <div id="head">Kentmere Club Assistant (Demo)</div>
    <div id="chat"></div>
    <div id="bar"><input id="text" placeholder="Type a message"><button onclick="send()">Send</button></div>
    <script>
      const sid = Math.random().toString(36).slice(2);
      const chat = document.getElementById('chat');
      function add(t,c){const d=document.createElement('div');d.className='msg '+c;d.textContent=t;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;}
      async function send(){
        const box=document.getElementById('text'); const m=box.value.trim(); if(!m)return;
        add(m,'me'); box.value='';
        const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({session_id:sid,message:m})});
        const data=await r.json(); add(data.reply,'bot');
      }
      add('Karibu Kentmere Club (DEMO). Reply:\\n1 Stay\\n2 Dining / Mbuzi\\n3 Activities\\n4 Event\\n5 Reception','bot');
    </script>
    """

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
    print("NEW LEAD:", state["service"], state["answers"], flush=True)
    sessions.pop(data.session_id, None)
    return {"reply": f"Asante. Your {state['service']} enquiry is sent to reception for confirmation."}
