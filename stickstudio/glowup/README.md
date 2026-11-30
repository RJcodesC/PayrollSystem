# 30 Days Glow Up — Dex series

Flat-cartoon Shorts series. Dex's ex invited him to her wedding as a joke; he has 30 days to glow up and
the top comment decides each next day's challenge.

- `toon.py`  — Dex rig; `g` (0..1) = glow-up amount drives belly, skin, stubble, hair, outfit, muscle.
- `rooms.py` — flat vector sets (bedroom with mess level, street, purple rays).
- `hud.py`   — DAYS LEFT / GLOW-UP % HUD, DAY stamp, captions (Luckiest Guy), tags, invite card, phone, comment card.
- `film.py`  — edge-tts timeline, captions + lip-sync, parallel cairo render, original music, loudnorm mux.
- `days/dayNN.py` — one file per episode. `python3 glowup/days/day01.py [preview]`.

Fonts (OFL/Apache) are in `assets/fonts` and installed to ~/.fonts automatically.
