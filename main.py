import os, json, urllib.request
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()
history = {}
API_KEY = os.environ.get("GEMINI_API_KEY", "")

SYSTEM = """You are the Kentmere Club assistant (DEMO) in Tigoni, Boma Road.
Kentmere offers: luxury stays/rooms, restaurant and nyama choma / mbuzi packages,
spa, heated pool, ziplining, archery, horse riding, grounds for weddings,
birthdays and corporate events. It has heritage since 1922.

Rules:
- Reply in the client's language: English, Kiswahili or Sheng. Be warm and brief.
- NEVER invent prices, availability, discounts or opening hours.
  Say reception will confirm exact price and availability.
- For any booking, naturally collect: what they want, date, number of people,
  name, and phone number. Ask only one or two things at a time.
- If they already gave details, do not ask again.
- Complaints, refunds, payment/M-Pesa issues: hand off to reception.
- When you have all booking details, summarise them and say reception will confirm.
- Do not show a numbered menu unless the client asks what you offer.
- Do not summarise or complete a booking until you know the service, date, people, name and phone.
- Never use markdown like **bold** or headings. Plain text only.
"""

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
        add(m,'me'); box.value=''; add('Typing...','bot');
        const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({session_id:sid,message:m})});
        const data=await r.json(); chat.lastChild.textContent=data.reply;
      }
      add('Jambo, karibu Kentmere Club. How can I help you today?','bot');
    </script>
    """

@app.get("/health")
def health():
    return {"status": "ok", "ai_key_found": bool(API_KEY)}

@app.post("/chat")
def chat(data: Chat):
    if not API_KEY:
        return {"reply": "AI key not found in Render. Check Environment variable name is exactly GEMINI_API_KEY"}
    msgs = history.setdefault(data.session_id, [{"role": "system", "content": SYSTEM}])
    msgs.append({"role": "user", "content": data.message})
    payload = json.dumps({
        "model": "gemini-3.5-flash-lite",
        "messages": msgs[-12:]
        }).encode()
    url = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    headers = {}
    headers = {}
    headers["Content-Type"] = "application/json"
    headers["Authorization"] = "Bearer " + API_KEY
    req = urllib.request.Request(url, data=payload, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            result = json.loads(r.read())
        reply = result["choices"][0]["message"]["content"]
    except Exception as e:
        return {"reply": "AI error: " + str(e)}
    msgs.append({"role": "assistant", "content": reply})
    return {"reply": reply}
