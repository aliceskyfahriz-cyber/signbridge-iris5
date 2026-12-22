# IRIS 5 Hackathon — submission draft (SignBridge)

Project name: **SignBridge — Two-Way ASL Conversation Bridge**

## Short description (≤1000 chars)

SignBridge is a two-way conversation bridge for Deaf ASL signers and hearing
English speakers, built for face-to-face moments: a service counter, a clinic
desk, a classroom. One side signs to the camera and IRIS 5 turns it into
large, high-contrast English text with timed segments and a confidence score.
The other side types — or taps a quick phrase — and a Sign-Speak avatar signs
the reply back in ASL video. Everything is visual: huge type, no audio
required, every state announced on screen, keyboard friendly, phone-ready.
It runs in two modes: a sample mode replaying real Sign-Speak outputs so
anyone can try it instantly, and a live mode through a small proxy that keeps
the API key server-side, exactly as a production deployment would.

## Problem / who it's for (≤1000 chars)

Everyday face-to-face communication still breaks down for Deaf people when no
interpreter is present: ordering food, checking in at a clinic, asking for
help at a counter. Writing notes back and forth is slow and strips away
language — ASL is a full language, not a fallback. SignBridge gives both
sides their own language on one shared screen. The Deaf signer signs
naturally and is read by IRIS 5; the hearing partner types and is answered by
a signing avatar, instead of expecting the Deaf person to lip-read or read
English. Quick phrases cover common counter exchanges, large type and high
contrast serve low-vision users too, and nothing depends on hearing a beep or
a voice prompt. The goal is dignity and speed in the small conversations that
make up daily life.

## How Sign-Speak is integrated (≤1000 chars)

SignBridge uses the Sign-Speak v1 API in both directions. Sign→Text sends a
camera clip or upload to POST /v1/sign/translations with model
iris.5.glance, polls GET /v1/sign/translations/{id}, and renders the returned
text, timed segments and confidence. Text→Sign sends typed text to
POST /v1/sign/generations with an slg.3 avatar model (five avatars offered,
from default-female to the v2 subjects) and plays the returned MP4. A stdlib
Python proxy holds the API key server-side and polls the async jobs, so the
browser never sees the key; sample mode replays real generated outputs for
keyless judging. Verified end-to-end: the avatar signed "Hello, thank you."
and IRIS 5 read that clip back as exactly "Hello, thank you." (confidence
0.73). Next step: real-time captions via /v1/realtime/calls (WebRTC).

## Which parts are new (≤1000 chars)

Everything in this repository was built during the hackathon: the Deaf-first
two-panel UI (camera recording, upload, quick phrases, avatar picker), the
key-hiding local proxy with async job polling, the sample/live dual-mode
design for safe public judging, and the verified sign→text→sign round-trip
test. No prior codebase was reused; only the Sign-Speak API itself and its
official documentation were used.

## Still needed before submitting

- [ ] Public hosting URL for the prototype (sample mode) that stays live
      through 5 Jan 2027
- [ ] Demo video ≤3 min (YouTube/Vimeo, English or ASL, no copyrighted media)
- [ ] Public repo link (or private repo shared with judges)
- [ ] Final check of every form field — submission is final, no edits
