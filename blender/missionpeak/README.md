# MissionPeak: 30 s vertical promo (Blender)

1080x1920, 24 fps, 30 s, 120 BPM. Bevelled 3D letters, clay-style objects, app cards and an original soundtrack.

| Time | Text | Visual |
|---|---|---|
| 0-4 | FIND YOUR MOTIVATION | sunrise over the peak |
| 4-7 | BRING YOUR PEOPLE | group hopping on the beat |
| 7-11 | SET A GOAL | "500 mi together" progress card, flag |
| 11-15 | COMPETE / OR TEAM UP | trophy, leaderboard, team |
| 15-19 | EVERY MILE COUNTS | hiker climbs the trail |
| 19-23 | HUDDLES / CARPOOLS | meetup pin, packed car |
| 23-26 | MORE OUTSIDE. MORE TOGETHER. | everyone at the peak |
| 26-30 | MISSION PEAK, missionpeak.app | 3D logo |

Challenge names and figures are the examples shown on missionpeak.app. The logo is traced from the App Store icon; swap in the official vector for final use.

**Full-quality render:** open `missionpeak.blend` (Blender 5.3.1+). On a Mac set Preferences > System > Cycles Render Devices > Metal and the scene device to GPU Compute, then Render Animation. Frames go to `render/`.
Then: `ffmpeg -framerate 24 -i render/f_%04d.png -i soundtrack.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k missionpeak.mp4`

**Rebuild:** `blender -b -P build.py` (Blender's Python needs fonttools), `python audio.py` (numpy, scipy), then build once more to embed the sound.
Font: Poppins (SIL OFL, licence in `assets/`). To try another, add `NAME-Bold.ttf` and `NAME-Black.ttf` to `assets/` and build with `MP_FONT=NAME`. Nunito is kept as the size reference.
