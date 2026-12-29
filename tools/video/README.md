# Social video kit (Zenta Calculator)

Every daily batch gets one short social video per new calculator, plus a thumbnail and a LinkedIn post.
The two pages in `examples/` (ultrasonic flow meter and thermowell wake frequency, 2026-12-29) are the approved reference
look: Santaji asked for "premium quality", then for clearer, larger, white text and a beautiful 0.4 s thumbnail at the start.
Open them, render a few stills and match that quality. Do not reuse their layout blindly: design the animation for each topic.

Work in a folder outside the repository (for example /home/claude/video-YYYY-MM-DD) holding `style.css`, `engine.js` and
`logo.svg` (copy of `public/favicon.svg`). The examples link `../style.css` and already have their own `logo.svg`.

## Files
- `style.css`: dark premium theme, type scale, glass cards, tiles, badge, URL pill, thumbnail styles.
- `engine.js`: timeline engine. `render(T)` shows `#thumb` while T < 0.4 s, then runs the scenes with t = T - 0.4.
  - `data-in` / `data-out` (s): element fades and slides in and out (`data-a` = up | left | scale).
  - `data-count`, `data-cs` (start), `data-cd` (duration), `data-dec`: numbers that count up.
  - `data-draw` / `data-dd` on SVG paths: line drawing (charts).
  - `window.custom(t)`: per-topic animation (pulses, flow streaks, vortices, bars, waves).
- `rec.cjs`: `node rec.cjs page.html out.mp4` renders the video; `node rec.cjs page.html x 0.1,3,8` saves stills;
  `node rec.cjs page.html thumb out.png` saves the thumbnail as PNG. Run with `NODE_PATH=$(npm root -g)`.
- `music.py`: original soundtrack (no samples, no licensing), 96 BPM, one bar = 2.5 s. `--seed` picks one of 4 chord
  progressions (use the day of the month so videos vary), `--cuts` adds whooshes before the scene changes, `--cta` adds
  the low hit at the closing scene.

## Spec
- 1080 x 1350 px (4:5), 30 fps, H.264 CRF 14, AAC 256 kb/s, about 30 to 35 s. File name `<calculator-slug>-1080x1350.mp4`.
- First 0.4 s: a full-screen thumbnail (`<div id="thumb">`): brand, kicker, big title "<Name> Calculator" with the gradient
  word, a topic illustration and one key number chip from the worked example, `zentacalculator.com` and a FREE pill.
  Also export it as `<calculator-slug>-thumbnail.png`.
- Scenes on 2.5 s multiples so cuts land on the music bars, typically: hook question (0 to 5), how it works animation
  (5 to 12.5), key number (12.5 to 17.5), formula and results tiles (17.5 to 22.5), chart or insight (22.5 to 27.5),
  closing scene with the calculator name and URL pill (27.5 to 32.5). Set `window.DUR` to the scene length (without the 0.4 s).
- Text must be clearly readable on a phone: body text white 40 px, labels at least 25 px, chart ticks 26 px, chart titles
  27 px white. Never use dim grey text on the dark background. No overlapping labels, nothing clipped, no em or en dashes.
- Every number on screen must equal the calculator default and the worked example on the page (take them from the batch
  generator, never retype by guess). Charts are drawn natively in SVG from the same formulas, not the small site images.
- Audio: `python3 music.py track.wav --dur <DUR> --cuts <scene starts> --cta <closing start> --seed <day>`, then
  `ffmpeg -i track.wav -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 track_n.wav`, then delay by the thumbnail:
  `ffmpeg -i track_n.wav -af "adelay=400|400,apad=pad_dur=0.1" -t <DUR+0.4> track_d.wav`, and mux with
  `ffmpeg -i v.mp4 -i track_d.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out.mp4`.
- Before the full render, save stills at the busiest moment of every scene plus the thumbnail, look at them, and fix any
  overlap, clipping or low-contrast text. After the render, grab 3 or 4 frames from the MP4 and look at them again.

## LinkedIn post (one per calculator)
Hook question, 2 or 3 short lines on how it works, the worked example numbers as a short emoji list (🔸 inputs, ✅ results),
one insight from the page, the live URL with 👉, 5 or 6 hashtags. Plain text, no em or en dashes, numbers exactly as on the page.

## Never
- Do not put rendered videos, thumbnails or audio in the repository (they are delivered to Santaji, not published).
- Do not use copyrighted music, stock footage, logos of other companies or photos of people.
