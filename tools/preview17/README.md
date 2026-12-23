# ChatGPT version (preview/) build kit

`preview/` = ChatGPT's 17.0.0-preview.3 (src/) + Claude's polish (new.js, new.css), built by build.py.

- Rebuild: `python3 -I tools/preview17/build.py` (writes preview/). Bump the version label and the `misha-preview-vN` cache name in build.py when you change something.
- build.py: own storage (prefix `pv17b:`), never the real family code, assets from ../, own service worker cache, return button, inaudible keep-alive, Tima upright, then new.js/new.css.
- new.js: Unit 3 Russian data (lines, pictures) + new screens for all units (our word bank, faces, microphone-first mission). Clip ids for Unit 3 come from u3-ru-clips.json (recorded Dec 21 2026, 20 lines, all Whisper-checked).
- Test: all_cards.py (every new card, both languages), walk_unit.py <unit> [es] (plays one unit with a fake microphone; serve /tmp/site with a symlink misha-app -> repo).
- Test family code is in /root/.mishaling_test_family_code (never in the repo). make_test_family logic: copy families/<real>/states/* to families/<test>/.
