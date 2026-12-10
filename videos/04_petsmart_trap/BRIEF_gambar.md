# BRIEF untuk Claude Code (laptop) — Pasang image-generator-mcp + gambar pertama video PetSmart

Di Claude Code (folder `Documents\FortuneFolly`) cukup ketik: `git pull, lalu baca dan jalankan videos/04_petsmart_trap/BRIEF_gambar.md`

---

You are working on my Windows laptop in the repo `Documents\FortuneFolly` (Fortune Folly YouTube channel). Goal: install the image-generator-mcp server so you can generate images with OpenAI's GPT Image API, then make the first style test for the new video "The Free Training That Cost $5,500" (PetSmart grooming story). Work step by step and STOP at each checkpoint marked ⛔ until I reply.

## Part 1 — Install

1. Check `node -v`. It must be 20 or higher. If not, tell me and stop.
2. Clone into a tools folder outside the video repo:
   `git clone https://github.com/ChristophLabestin/image-generator-mcp.git %USERPROFILE%\tools\image-generator-mcp`
   then run `npm install` inside it.
3. Before using it, read `src/*.js` and confirm the server only calls `api.openai.com` and does nothing else risky. (Already reviewed once: it only fetches the OpenAI API, and only runs `sips`, which doesn't exist on Windows, so inline previews of large images are skipped. That's fine.) Tell me if you see anything different.
4. Create the folder `%USERPROFILE%\.config\image-generator-mcp\` and an empty file `.env` in it containing the single line `OPENAI_API_KEY=` and nothing after the `=`.
   ⛔ STOP and tell me: "Paste your key into that .env file yourself." Do NOT ask me to paste the key into this chat, and never print, echo, or log the key.
5. After I confirm, register the server for Claude Code (user scope), with the output folder set to this repo:
   `claude mcp add image-generator --scope user -e IMAGE_OUTPUT_DIR=%USERPROFILE%\Documents\FortuneFolly\videos\04_petsmart_trap\images -- node "%USERPROFILE%\tools\image-generator-mcp\src\index.js"`
   (Use the real absolute paths. Do not put the API key in this command.)
6. Copy `skills\image-generation` from the cloned repo into `%USERPROFILE%\.claude\skills\`.
7. Run `npm run smoke` in the cloned folder (no image calls, no cost). Run `claude mcp list` and confirm `image-generator` is connected.
   ⛔ STOP and tell me to restart Claude Code. After the restart I will say "lanjut".

## Part 2 — First images (low quality, cheap drafts)

The prompts are in `videos\04_petsmart_trap\prompts_batch1.md` and the narration in `videos\04_petsmart_trap\naskah_v1.md`. Read both first. Ignore the ChatGPT-specific "Cara pakai" notes there; the Style Lock and scene prompts are what matter.

Rules for every image:
- Model `gpt-image-2` (or the best one `list_image_models` shows), size 1536x1024 landscape, **quality low** for drafts.
- Prepend the full STYLE + RULES block from "PROMPT 0 — Style Lock" to every prompt, because the API has no chat memory.
- No real logos, no brand names, no readable text in the images. Text, numbers and charts are added later as overlays.
- Save with exact codes as file names: `C1_kayla_sheet.png`, `L2_salon.png`, `S01.png`, etc., into `videos\04_petsmart_trap\images\drafts\`.
- Keep a log `videos\04_petsmart_trap\images\gen_log.csv` with: code, model, quality, prompt file section, cost estimate, date.
- This repo's CLAUDE.md says not to touch `web/`, `tools/`, `audio/cues.json` and that `proyek.json` points at the Pepsi video. Don't change any of those for this task.
- Never regenerate the same image more than twice without asking me. Keep a running cost total and tell me after each batch.

Step A — make C1 (Kayla character sheet) **2 variants**, C3 (supporting cast) 1 variant, and L1–L4 locations 1 variant each.
Then build ONE contact sheet image `videos\04_petsmart_trap\images\review\review_sheets.jpg` (grid with each image's code as a label) so I can review everything at once.
⛔ STOP. Show me the contact sheet path and the cost so far. Wait until I pick the Kayla variant and approve the style.

Step B (only after my approval) — make C2 (Kayla casual) using `edit_image` with the approved C1 sheet as the input/reference image so the face and outfit stay identical.
Then scenes S01–S22: for each scene, call `edit_image` with the relevant approved character sheet(s) and location sheet as reference images, plus the Style Lock block and the scene prompt. Still quality low.
Make a numbered storyboard contact sheet `videos\04_petsmart_trap\images\review\storyboard_S01-S22.jpg` (4 columns, code + the matching VO line under each frame, taken from the VO script).
⛔ STOP and show me. I will mark which frames to redo. Only after I approve do we re-render the approved frames at quality medium or high into `videos\04_petsmart_trap\images\final\`.

## Part 3 — Housekeeping
- Add `videos/04_petsmart_trap/images/drafts/` to `.gitignore` if the drafts get large. Commit and push the final images, the contact sheets and `gen_log.csv` so I (and Claude in chat) can review from GitHub.
- Commit messages in English, short.
