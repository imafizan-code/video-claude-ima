# Dead Echoes – review talking head (HyperFrames)

Footage, poster and audio are not committed; they live in the Drive folder.

1. `tr.py` – transcribe clips to `work/`
2. `edl.py` – cut list (hook moved first, pauses and repeats removed)
3. `base.sh <n>` – render each cut, HLG to SDR; then `mux.sh` joins video and voice
4. `sound.py` – synthesised music bed and SFX
5. `build.py` – writes `index.html`; render with `npx hyperframes render . --sdr`

## set2

Second talking-head shoot (23 Dec 2026, 8 clips), 59 seconds; `long/` holds the 103-second variant. Scripts carry a `B` suffix; same pipeline as above.

Background replacement: `matte.py` (RobustVideoMatting), `bg.py` (procedural forest and figure), `comp.sh` (composite).
