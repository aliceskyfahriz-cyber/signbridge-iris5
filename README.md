# SignBridge — Two-Way ASL Conversation Bridge

Built for the **IRIS 5 Hackathon** (Sign-Speak). SignBridge lets a Deaf ASL
signer and a hearing English speaker hold a face-to-face conversation on one
screen:

- **Sign → Text** — camera recording or video upload is translated by
  Sign-Speak **IRIS 5** (`iris.5.glance`) into large, high-contrast English
  text with timed segments and a confidence score.
- **Text → Sign** — typed text (with one-tap quick phrases for service
  counters) is signed back by a Sign-Speak **avatar** (`slg.3` models, five
  avatars to choose from).

Designed Deaf-first: huge type, high contrast, no audio required, every
state announced visually, keyboard friendly, works on a phone.

## Run it

Sample mode needs nothing but a static file server (real pre-generated
Sign-Speak outputs are bundled in `assets/`):

```bash
cd iris5 && python3 server.py        # http://127.0.0.1:8765
```

Live mode additionally needs an API key **on the server side** — the key
never reaches the browser:

```bash
SIGN_SPEAK_API_KEY=<your key> python3 server.py
```

(In the author's Muse environment the key is injected from a secure vault
via a surrogate helper instead; see `server.py`.)

Then open the page and switch to **Live mode**.

## Architecture

```
Browser (index.html) ──► local proxy (server.py) ──► api.sign-speak.com/v1
  camera / upload            holds the key            POST /sign/translations (iris.5.glance)
  typed text                                          POST /sign/generations  (slg.3 avatar)
                                                      poll GET .../{id} until completed
```

- Async jobs: POST returns `202` + `status: queued`; the proxy polls
  `GET /v1/sign/{translations,generations}/{id}` until a terminal status.
- Clips are sent inline as base64 (`input: {data, mime_type}`); larger media
  would use `POST /v1/files` + `file_id`, or a public HTTPS `url`.
- Production upgrade path: real-time captions over WebRTC
  (`POST /v1/realtime/client_secrets` + `POST /v1/realtime/calls`,
  data channel `sign-speak-events`), and publishable keys with per-key
  quotas for direct browser clients.

## Verified live (22 Dec 2026)

- `POST /v1/sign/generations` "Hello, thank you." → completed in ~5 s,
  1.55 s avatar MP4 (`assets/sample-avatar-hello.mp4`), usage 1.55 input s.
- That clip fed back to `POST /v1/sign/translations` (`iris.5.glance`) →
  text **"Hello, thank you."**, confidence 0.73, segment 0.45–1.40 s
  (`assets/sample-translation.json`). A full sign→text→sign round trip.
- Live proxy `POST /api/generate` "Nice to meet you." → completed, 0.875 s.

## Files

- `index.html` — the whole UI (sample + live modes)
- `server.py` — stdlib-only static server + API proxy
- `assets/sample-avatar-hello.mp4`, `assets/sample-translation.json` — real
  Sign-Speak outputs replayed in sample mode
- `SUBMISSION.md` — hackathon submission texts
