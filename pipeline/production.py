"""Render the final cinematic edition with Amharic narration, original score and subtitles."""
import json
import math
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FPS = 24

def run(args):
    subprocess.run(args, check=True)

def font(size, bold=False):
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
    )
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

def wrap_words(draw, text, fnt, max_width):
    lines, current = [], ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def make_scene(source, destination, subtitle, size=(1080, 1920), title=False):
    w, h = size
    if title:
        img = Image.new("RGB", size, (24, 17, 13))
        d = ImageDraw.Draw(img)
        # restrained cinematic gold frame and typography
        d.rounded_rectangle((int(w*.07), int(h*.27), int(w*.93), int(h*.73)),
                            radius=28, outline=(174, 132, 76), width=max(2, w//500))
        title_font = font(max(38, w//13), True)
        sub_font = font(max(20, w//34))
        title_text = "ETHIOPIAN COFFEE"
        box = d.textbbox((0, 0), title_text, font=title_font)
        d.text(((w-(box[2]-box[0]))/2, h*.42), title_text,
               font=title_font, fill=(238, 205, 153))
        d.line((w*.30, h*.53, w*.70, h*.53), fill=(174,132,76), width=max(2,w//540))
        note = "Taste • Terroir • Tradition | AI-generated film"
        box = d.textbbox((0, 0), note, font=sub_font)
        d.text(((w-(box[2]-box[0]))/2, h*.56), note,
               font=sub_font, fill=(231, 220, 205))
    else:
        with Image.open(source) as original:
            original = original.convert("RGB")
            sw, sh = original.size
            target_ratio = w / h
            source_ratio = sw / sh
            if source_ratio > target_ratio:
                nw = int(sh * target_ratio)
                left = (sw - nw)//2
                original = original.crop((left, 0, left+nw, sh))
            else:
                nh = int(sw / target_ratio)
                top = (sh - nh)//2
                original = original.crop((0, top, sw, top+nh))
            img = original.resize((w, h), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(img, "RGBA")
        # Subtle lower gradient panel for legible captions.
        panel_top = int(h*.78)
        for y in range(panel_top, h):
            alpha = int(170 * (y-panel_top)/(h-panel_top))
            d.line((0, y, w, y), fill=(12, 8, 6, alpha))
        fnt = font(max(24, w//27), True)
        lines = wrap_words(d, subtitle, fnt, int(w*.82))
        line_h = int(fnt.size*1.35)
        y = h - 70 - len(lines)*line_h
        for line in lines:
            box = d.textbbox((0,0), line, font=fnt, stroke_width=1)
            x = (w-(box[2]-box[0]))/2
            d.text((x,y), line, font=fnt, fill=(255,248,235,255),
                   stroke_width=2, stroke_fill=(20,12,8,220))
            y += line_h
    img.save(destination, quality=95)

def synthesize_score(path, seconds):
    """Original soft plucked pentatonic-inspired electronic underscore."""
    sr = 44100
    melody = [220.00, 261.63, 293.66, 329.63, 392.00, 329.63, 293.66, 261.63]
    chords = [(110.0,164.81,220.0), (130.81,196.0,261.63),
              (146.83,220.0,293.66), (98.0,146.83,196.0)]
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        for start in range(0, seconds*sr, 4096):
            buf = bytearray()
            for i in range(start, min(start+4096, seconds*sr)):
                t = i/sr
                beat = int(t/1.5)
                f = melody[int(t/0.75) % len(melody)]
                phase = (t*f) % 1.0
                pluck = math.exp(-5.5*phase)*math.sin(2*math.pi*f*t)
                chord = chords[(beat//4) % len(chords)]
                pad = sum(math.sin(2*math.pi*n*t) for n in chord)/3
                pulse = math.sin(2*math.pi*82*t) * (1.0 if t % 1.5 < .10 else .12)
                fade = max(0.0, min(1.0, t/3.0, (seconds-t)/4.0))
                value = (0.075*pluck + 0.035*pad + 0.018*pulse)*fade
                sample = int(max(-.8, min(.8, value))*32767)
                packed = sample.to_bytes(2, "little", signed=True)
                buf.extend(packed + packed)
            wf.writeframes(buf)

def main():
    data = json.loads((ROOT/"storyboard.json").read_text(encoding="utf-8"))
    shots = data["shots"]
    total = int(data["project"]["total_duration_seconds"])
    if sum(int(s["duration"]) for s in shots) != total:
        raise ValueError("Storyboard shot durations must equal project duration")
    collage_path = ROOT/"assets/coffee_ceremony_collage.jpg"
    if not collage_path.exists():
        raise FileNotFoundError(f"Required Ethiopian heritage collage missing: {collage_path}")
    OUT.joinpath("audio").mkdir(parents=True, exist_ok=True)
    OUT.joinpath("final").mkdir(parents=True, exist_ok=True)
    temp = OUT/"tmp"
    temp.mkdir(parents=True, exist_ok=True)

    # Split the supplied nine-panel heritage collage into nine independent scenes.
    with Image.open(collage_path) as source:
        collage = source.convert("RGB")
        sw, sh = collage.size
        scenes = []
        for row in range(3):
            for col in range(3):
                p = temp/f"source_scene_{row*3+col+1:02d}.jpg"
                collage.crop((round(col*sw/3), round(row*sh/3),
                              round((col+1)*sw/3), round((row+1)*sh/3))).save(p, quality=96)
                scenes.append(p)

    speech = OUT/"audio/amharic_narration.mp3"
    script = " ".join(s.get("narration_am", "").strip() for s in shots if s.get("narration_am"))
    if not script:
        raise ValueError("No Amharic narration found in storyboard")
    gTTS(text=script, lang="am", slow=False).save(str(speech))
    score_path = OUT/"audio/original_instrumental.wav"
    synthesize_score(score_path, total)
    (OUT/"audio/amharic_narration.txt").write_text(script, encoding="utf-8")

    for label, width, height in (("vertical",1080,1920), ("horizontal",1920,1080)):
        folder = temp/label
        folder.mkdir(parents=True, exist_ok=True)
        clips = []
        for index, shot in enumerate(shots):
            still = folder/f"scene_{index+1:02d}.jpg"
            if index < len(scenes):
                source = scenes[index]
                make_scene(source, still, shot.get("subtitle_en", ""), (width,height))
            else:
                make_scene(None, still, "", (width,height), title=True)
            duration = int(shot["duration"])
            frames = duration*FPS
            clip = folder/f"{index:02d}.mp4"
            clips.append(clip)
            # Gentle Ken Burns movement; high-quality H.264 intermediate.
            vf = (f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                  f"crop={width}:{height},zoompan=z='min(zoom+0.00045,1.045)':"
                  f"d={frames}:s={width}x{height}:fps={FPS},"
                  "fade=t=in:st=0:d=0.45,format=yuv420p")
            run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1",
                 "-i",str(still),"-t",str(duration),"-vf",vf,"-an",
                 "-c:v","libx264","-preset","medium","-crf","19","-r",str(FPS),str(clip)])
        listing = folder/"concat.txt"
        listing.write_text("".join(f"file '{p.resolve()}'\n" for p in clips), encoding="utf-8")
        picture = folder/"picture.mp4"
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat",
             "-safe","0","-i",str(listing),"-c","copy",str(picture)])
        output = OUT/"final"/f"the_last_cup_{label}.mp4"
        # Keep narration clear over the score, then fade both tracks gently at the end.
        mix = ("[1:a]volume=1.0,highpass=f=90,acompressor=threshold=0.10:ratio=2.5[n];"
               "[2:a]volume=0.55,afade=t=in:st=0:d=2,afade=t=out:st=70:d=5[m];"
               "[n][m]amix=inputs=2:duration=longest:dropout_transition=2,"
               "alimiter=limit=0.95,afade=t=out:st=72:d=3[a]")
        run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(picture),
             "-i",str(speech),"-i",str(score_path),"-filter_complex",mix,
             "-map","0:v","-map","[a]","-t",str(total),"-c:v","copy",
             "-c:a","aac","-b:a","256k","-movflags","+faststart",str(output)])
        print(f"[render] Created {output} ({width}x{height}, {total}s)")
    print("[success] Vertical and horizontal films include Amharic TTS, original score and English subtitles.")

if __name__ == "__main__":
    main()
