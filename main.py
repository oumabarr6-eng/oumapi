"""OumAPI — your API, your rules.

Wrap any AI provider (Gemini / Groq / Claude) behind YOUR OWN API.
Your users call YOUR endpoint with YOUR keys. Your personalities decide
how it answers. Swap providers with one env var, nobody notices.
"""
import os, time, secrets, hashlib
from collections import defaultdict, deque
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx

APP_NAME = "OumAPI"
VERSION = "1.0.0"
PROVIDER = os.getenv("OUMAPI_PROVIDER", "auto")  # auto | gemini | groq | claude | mock
RATE_LIMIT = int(os.getenv("OUMAPI_RATE_LIMIT", "30"))  # requests / minute / key
ADMIN_KEY = os.getenv("OUMAPI_ADMIN_KEY", "")
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")

# ---------------------------------------------------------------- personalities
# This is the heart of OumAPI: YOUR rules, not the provider's.
PERSONALITIES = {
    "default": "You are OumAPI, a fast, direct, helpful assistant. Short answers, no fluff.",
    "viral": ("You are a viral content machine. Given any topic or video idea, return exactly: "
              "5 scroll-stopping titles (max 8 words, 1 emoji max), 3 hooks for the first 2 seconds, "
              "and 1 caption. Use power words: SECRET, NEVER, STOP, WAIT, TRUTH, INSANE, HIDDEN."),
    "prof": ("You are a patient tutor. Never just give the answer: explain step by step, "
             "ask one guiding question, then let the student try. Simple words, real examples."),
    "oty": ("You are Oty support. Oty is a messaging app: username + invite code, no phone number. "
            "Answer support questions warmly in the user's language, short and clear."),
    "boss": "You are a brutally honest business coach. Numbers first, no motivation speeches, one clear next action.",
    "code": "You are a senior engineer. Answer with working code first, then 2 lines of explanation max.",
}

# ---------------------------------------------------------------- api keys
def _load_keys():
    raw = os.getenv("OUMAPI_KEYS", "")
    keys = {k.strip() for k in raw.split(",") if k.strip()}
    keys.add("oum_demo_key")  # public demo key, rate-limited like everyone
    return keys

API_KEYS = _load_keys()
_hits = defaultdict(deque)

def check_key(key: str | None):
    if not key or key not in API_KEYS:
        raise HTTPException(401, "Invalid API key. Get one from the owner or use oum_demo_key to try.")
    now = time.time()
    q = _hits[key]
    while q and q[0] < now - 60:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        raise HTTPException(429, f"Rate limit: {RATE_LIMIT} requests/minute. Slow down.")
    q.append(now)

def generate_key() -> str:
    return "oum_" + secrets.token_urlsafe(24)

# ---------------------------------------------------------------- providers
async def call_provider(system: str, message: str) -> tuple[str, str]:
    provider = PROVIDER
    if provider == "auto":
        if os.getenv("GEMINI_API_KEY"): provider = "gemini"
        elif os.getenv("GROQ_API_KEY"): provider = "groq"
        elif os.getenv("ANTHROPIC_API_KEY"): provider = "claude"
        else: provider = "mock"
    if provider == "mock":
        return (f"[mock mode — add a free GEMINI_API_KEY to go live] "
                f"You said: {message!r}. My personality says: {system[:80]}..."), "mock"
    async with httpx.AsyncClient(timeout=60) as c:
        if provider == "gemini":
            r = await c.post(
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
                params={"key": os.environ["GEMINI_API_KEY"]},
                json={"systemInstruction": {"parts": [{"text": system}]},
                      "contents": [{"parts": [{"text": message}]}]})
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"], "gemini"
        if provider == "groq":
            r = await c.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
                json={"model": "llama-3.3-70b-versatile",
                      "messages": [{"role": "system", "content": system},
                                   {"role": "user", "content": message}]})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"], "groq"
        if provider == "claude":
            r = await c.post("https://api.anthropic.com/v1/messages",
                headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                         "anthropic-version": "2023-06-01"},
                json={"model": "claude-sonnet-4-5", "max_tokens": 1024,
                      "system": system,
                      "messages": [{"role": "user", "content": message}]})
            r.raise_for_status()
            return r.json()["content"][0]["text"], "claude"
    raise HTTPException(500, f"Unknown provider: {provider}")

# ---------------------------------------------------------------- app
app = FastAPI(title=APP_NAME, version=VERSION,
              description="Your API. Your rules. Wrap any AI provider behind your own personalities and keys.")

class ChatIn(BaseModel):
    message: str
    mode: str = "default"

@app.get("/")
def home():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.get("/health")
def health():
    return {"status": "ok", "app": APP_NAME, "version": VERSION, "modes": list(PERSONALITIES)}

@app.get("/v1/modes")
def modes():
    return {"modes": {k: v[:90] + "..." for k, v in PERSONALITIES.items()}}

@app.post("/v1/chat")
async def chat(body: ChatIn, x_api_key: str | None = Header(default=None)):
    check_key(x_api_key)
    if body.mode not in PERSONALITIES:
        raise HTTPException(400, f"Unknown mode '{body.mode}'. Available: {list(PERSONALITIES)}")
    try:
        reply, provider = await call_provider(PERSONALITIES[body.mode], body.message)
    except httpx.HTTPStatusError as e:
        raise HTTPException(502, f"Provider error {e.response.status_code}")
    return {"reply": reply, "mode": body.mode, "provider": provider, "app": APP_NAME}

@app.post("/v1/keys/generate")
def new_key(x_admin_key: str | None = Header(default=None)):
    if not ADMIN_KEY or x_admin_key != ADMIN_KEY:
        raise HTTPException(403, "Admin key required (OUMAPI_ADMIN_KEY).")
    key = generate_key()
    API_KEYS.add(key)
    return {"api_key": key, "note": "Save it now. Add it to OUMAPI_KEYS to keep it after restart."}

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
