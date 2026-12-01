# The Last Cup — Walkthrough Recording Script

**Target length:** 4:30–5:00. This is a speaking guide. Record an actual screen video; this document is not the walkthrough deliverable.

## 0:00–0:35 — Introduction

“Hello, my name is Hayyu Ragea Chewaka. This is my project, *The Last Cup*, an AI-assisted short film inspired by the Ethiopian coffee ceremony. I wanted to explore how a familiar cultural ritual can carry memory, belonging and heritage across generations. The intended audience is Ethiopians and anyone interested in cultural storytelling.”

## 0:35–1:20 — Storyboard and structure

“Here is storyboard.json. It defines the ten shots, each shot's duration, Amharic narration, English subtitle, visual prompt, motion prompt and reason for inclusion. The total planned duration is 75 seconds. The schema and validation step help catch invalid storyboard data before production.”

**On screen:** Open storyboard.json and schema/storyboard.schema.json. Show the ten shot IDs and duration fields.

## 1:20–2:00 — Pipeline

“The production code separates validation, keyframe preparation, narration, music and assembly. The Windows instructions and GitHub Actions workflow document how to run the production. The run log records production events. The current implementation uses a generated illustrative image asset, Amharic text-to-speech and an original synthesized instrumental track; it does not claim to use real family recordings or authentic field recordings.”

**On screen:** Show pipeline files, README instructions and the latest successful Actions run.

## 2:00–2:45 — One real engineering decision

“An important decision was to label the soundtrack honestly. It is a procedurally synthesized accompaniment, not a recording of traditional Ethiopian musicians. I also documented that the visuals are AI-generated illustrations and that pronunciation and cultural details need review. This avoids presenting generated material as documentary evidence.”

**On screen:** Show README.md and ETHICS.md. Only describe issues and fixes that you personally verified.

## 2:45–4:20 — Live change and rerun (required evidence)

“Now I will make one small change to a shot prompt in storyboard.json, validate the storyboard, and rerun production. I will show the changed shot and the resulting log/output so the regeneration is observable.”

**On screen, in the actual recording:**
1. Make a real, small edit to one shot's `image_prompt` (record the original and changed value).
2. Save the file.
3. Run `python -m pipeline.validate`.
4. Run the documented production command or GitHub Actions workflow.
5. Show the actual console/Actions result and the generated output file(s).

**Important:** The current repository's pipeline may rebuild the full montage rather than cache/regenerate only one changed shot. Do not claim selective caching unless you have implemented and demonstrated it. If the run rebuilds all shots, say so honestly and record it as a limitation.

## 4:20–5:00 — Deliverables and close

“Here are the final vertical and horizontal versions. I checked the duration, aspect ratio, narration, music, subtitles and AI disclosure card. This project taught me that a strong AI film needs more than generation: it needs a clear story, review, reproducible production and honest disclosure. Thank you.”

**Before upload:** Ensure the recording is under five minutes, contains the real screen actions above, and is shared with anyone-with-link viewer access.
