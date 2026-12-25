# Otter-style 3D SaaS animation (Blender recreation)

Study based on [Paniv's Otter AI animation](https://www.youtube.com/watch?v=v2z_JaQoXcQ).
25 s, 24 fps, 1920x1080. Personal study: the original design is Paniv's and the Otter name and logo are Otter.ai's.

**Reference used:** the thumbnail and three preview stills, plus the transcript. The full video was not available.
- Matched to stills: orb and mark, call window with speech blob, wavy glass cards, gradient background.
- Designed from the narration: transcript wall, "no manual notes" pills, speaker-label transcript, call to action, and all motion and timing.

**Open and render:** open `otter_recreation.blend` (made with Blender 5.3.1; fonts and images are packed). Timeline markers name each shot.
On a Mac: Preferences > System > Cycles Render Devices > Metal, set the scene device to GPU Compute, then Render > Render Animation.
Frames go to `render/` next to the file.

**Swap the people:** replace the images in the `Speaker A` and `Speaker B` materials (portrait, 2:3).

**Rebuild:** `python make_assets.py` (needs pillow and fonttools), then `blender -b -P build.py`.
