# Five-minute production walkthrough — Ethiopian Coffee: Taste, Terroir & Tradition

**Goal:** record a real screen walkthrough (maximum five minutes) showing the repository, one storyboard edit, the actual render command, logs and output verification. This file is a guide, not a recording.

## Recording sequence (target 4:30)

1. **0:00–0:35 — Project overview**
   - Open the GitHub repository and show `storyboard.json`, `pipeline/production.py`, and `.github/workflows/render.yml`.
   - Explain that the film is 75 seconds, with Amharic narration, English subtitles, an original synthesized instrumental score, and vertical/horizontal exports.

2. **0:35–1:20 — Explain the storyboard**
   - Show the ten shots: Ethiopian highlands and Arabica diversity; terroir; Sidama, Yirgacheffe, Harrar and Jimma; hand-picking and processing; roasting, jebena brewing and the coffee ceremony.
   - Explain that the regional tasting notes are presented as profiles, not guarantees for every lot.

3. **1:20–2:00 — Edit one prompt live**
   - In `storyboard.json`, find `shot_03` and change only its `image_prompt` to a clearly described Ethiopian highland coffee farm scene.
   - Save the file. Show the exact changed line in the editor.

4. **2:00–3:10 — Run the real pipeline**
   - In PowerShell from the repository root:
     ```powershell
     python -m pipeline.validate
     python -m pipeline.production
     ```
   - Show the actual terminal output. Do not paste fabricated logs or claim the run succeeded unless it does.
   - The renderer uses the repository's supplied coffee-ceremony montage as scene imagery, synthesizes Amharic speech with gTTS, creates an original algorithmic score, and assembles MP4s with FFmpeg.

5. **3:10–4:30 — Verify outputs**
   - Show `outputs/final/the_last_cup_vertical.mp4` and `outputs/final/the_last_cup_horizontal.mp4`.
   - Verify dimensions, duration and audio streams:
     ```powershell
     ffprobe -v error -show_entries stream=codec_type,width,height -show_entries format=duration -of json outputs/final/the_last_cup_vertical.mp4
     ffprobe -v error -show_entries stream=codec_type,width,height -show_entries format=duration -of json outputs/final/the_last_cup_horizontal.mp4
     ```
   - Play both exports briefly and confirm audible Amharic narration and music.

## Important honesty checks

- The repository's current renderer crops a supplied 3×3 image montage into scene stills; it does **not** generate a new image for every storyboard prompt. Explain this limitation accurately.
- gTTS is text-to-speech, not a human voice recording.
- The score is algorithmically synthesized, not a traditional Ethiopian field recording.
- The end card discloses AI-generated content.
- Upload the actual MP4 screen recording of this walkthrough to the assignment submission. This Markdown guide is not a substitute.
