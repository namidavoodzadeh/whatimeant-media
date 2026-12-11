# Study v3 renderer (code only, no paid tools)
npm i @fontsource/inter @fontsource/manrope @fontsource/newsreader @fontsource/caveat   # in this folder
pip install playwright (if missing); python3 music.py music.wav
python3 render.py specs/<id>.json out music.wav   -> out/<id>-tt.mp4 (SFX only, TikTok adds a CML track) and out/<id>-ig.mp4 (SFX + music bed, for Instagram/YouTube)
python3 carousel.py specs/<id>.json out           -> out/<id>-tt-N.jpg (1080x1920) and out/<id>-ig-N.jpg (1080x1350)
Spec element kinds (scene.html): hook, hd, thread{msgs: from me|them, dots, big}, opts{items, gap, top}, cd (countdown until), cap (big caption), card (lab, text, src), lbl (example|pov), end.
Safe area: x 60-940, y 220-1540. Check frames before scheduling.
