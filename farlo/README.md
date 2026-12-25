# Farlo: 3D explainer (fictional travel app)
30 s, 1920x1080, 24 fps. Modelled, animated and rendered in Blender (Cycles) from Python.
- `lib.py`: modelling, materials, animation helpers · `film.py`: the 8 shots · `render.sh`: full render, resumable
- `vo.py`: voiceover (Kokoro TTS, synthetic voice) · `audio.py`: synthesised music and effects, final mix
- `finish.sh FRAMEDIR`: joins frames and sound into `out/farlo.mp4`

Setup: `pip install bpy numpy scipy shapely soundfile kokoro-onnx` (Python 3.13).
Save a shot as an editable Blender file: `python film.py 3 out blend`
Credits: Archivo font (SIL OFL), Natural Earth land data via world-atlas.
