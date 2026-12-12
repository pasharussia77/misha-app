Mishaling working tools (no keys inside; scripts read keys from environment variables EL for ElevenLabs and OAI for OpenAI).
vox/      voice generation and listening-page scripts (lib.py has the voice IDs and the recipe; run_all.py is the resumable batch; manifest.json lists every Christmas clip)
xmpics/   faces.py / body.py: portraits to talking-face and full-body frames (mouth patch through OpenAI image edits)
build/    xm_module.js (Christmas course code), xm.css, gloss.json, patch.py, and the test scripts (test.py, e2e*.py, assets_check.py, dash.py, reg.py, vocab.py)
anim/     ids of the loading-screen pictures
The Christmas course is already inside index.html in the repo; edit it there. These files are only a convenience copy of the working folder.

Paths: the scripts expect the old working layout /home/claude/{vox,xmpics,build,anim} and the repo at /home/claude/misha-app; copy the folders there (or edit the paths). Keys come from the environment (EL, OAI), never from a file in the repo. Needs ffmpeg, Python with Pillow, numpy, scipy, opencv, playwright.
Saved Dec 12 2026 (tools only, no app change, no version bump).
