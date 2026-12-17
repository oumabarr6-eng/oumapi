# OumAPI ⚡

![Python](https://img.shields.io/badge/python-3.11+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688) ![License](https://img.shields.io/badge/license-MIT-green) ![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen)

**Your API. Your rules.**

OumAPI wraps any AI provider — **Gemini (free), Groq (free), or Claude** — behind **your own API**. Your users call *your* endpoint with *your* keys. *Your* personalities decide how it answers. Swap the provider with one env var and nobody notices.

> The provider is the engine. **You** own the car.

## Try it in 10 seconds

```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "X-API-Key: oum_demo_key" \
  -H "Content-Type: application/json" \
  -d '{"message": "a player dunks over a car", "mode": "viral"}'
```

## Personalities (the whole point)

| Mode | What it does |
|---|---|
| `viral` | 5 scroll-stopping titles, 3 hooks, 1 caption. Power words only. |
| `prof` | Patient tutor. Explains step by step, never just gives the answer. |
| `oty` | Support bot for the Oty messaging app, answers in your language. |
| `boss` | Brutally honest business coach. Numbers first, one next action. |
| `code` | Senior engineer. Working code first, 2 lines of explanation. |
| `default` | Fast, direct, no fluff. |

Add your own in 1 line in `app/main.py` → `PERSONALITIES`.

## Install in 1 minute

```bash
git clone https://github.com/oumabarr6-eng/oumapi.git
cd oumapi
pip install -r requirements.txt
cp .env.example .env   # paste a FREE Gemini key: https://aistudio.google.com/apikey
uvicorn app.main:app --reload
```

Open http://localhost:8000 — demo page included. No key yet? It runs in **mock mode** so you can test everything first.

## Your keys, your users

```bash
# generate a key for a user (admin only)
curl -X POST http://localhost:8000/v1/keys/generate -H "X-Admin-Key: YOUR_ADMIN_KEY"
```

- Per-key rate limiting (default 30 req/min)
- Keys live in env vars, never in code
- `GET /v1/modes` lists personalities, `GET /health` for uptime checks

## Swap providers, keep your API

```bash
OUMAPI_PROVIDER=gemini   # free
OUMAPI_PROVIDER=groq     # free, very fast
OUMAPI_PROVIDER=claude   # paid, smartest
OUMAPI_PROVIDER=auto     # first key found wins
```

Your users change **nothing**. That's the power of owning the API layer.

## Deploy free

Render, Railway, Fly.io or any VPS: start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, set your env vars, done.

## Tests

```bash
pip install pytest && pytest -q
```

## License

MIT — built by [Oumar Barry](https://github.com/oumabarr6-eng). Star it if you build your own API on top. ⭐

---

## Why OumAPI exists

Every big AI company sells you *their* API, with *their* rules, *their* pricing, *their* personality. OumAPI flips that: **you** put your name on the API, **you** decide how it answers, **you** give keys to your users. The model underneath is just an engine you can swap in one line — Gemini today, Claude tomorrow, your own model later. Your users never change a thing.

That is how real products are built: own the layer your users touch.

## Architecture

```
Your users ──▶ OumAPI (your keys, your personalities, your rate limits)
                    │
                    ├──▶ Gemini   (free tier)
                    ├──▶ Groq     (free, ultra fast)
                    └──▶ Claude   (paid, smartest)
```

- **FastAPI** backend, async, production-ready
- **Your own API keys** with per-key rate limiting
- **Personalities** = system prompts you control, 1 line to add a new one
- **Provider-agnostic**: one env var swaps the engine
- **Mock mode**: runs with zero keys so anyone can test in 10 seconds
- **Demo page** included, dark premium UI
- **No secrets in code**, ever. Everything via environment variables.

## Roadmap

- [ ] Streaming responses
- [ ] Usage dashboard per key
- [ ] Persistent keys in a database
- [ ] More personalities (fitness coach, story writer, translator...)
- [ ] One-click deploy buttons

## Author

**Oumar Barry** — 15 years old, builder from New York, United States. 🇺🇸

Oumar builds real products: **Oty** (a messaging app with no phone number), **Viral Vault** (a Snapchat media brand), **@Oum.x** (a YouTube dark ambience channel), and now **OumAPI**. He learns by shipping, and he ships every day.

- GitHub: [@oumabarr6-eng](https://github.com/oumabarr6-eng)

If OumAPI helps you build your own API, drop a ⭐ — it means a lot.
