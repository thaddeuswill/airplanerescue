# Store disclosure: Steam and itch (audit P1)

Source of truth: `docs/PROVENANCE.md`. Update this file whenever that table changes. Written 2026-12-06 from
Thad's answers; the "Check before submitting" list at the end is what is still open.

## Steam: Content Survey, "AI generated content"
Steam asks about **pre-generated** content (made with AI tools during development and shipped) and **live-generated**
content (made by AI while the game runs).

- **Pre-generated content: Yes.** Categories to tick: art (3D models, textures, 2D pictures and icons) and, until the
  text is rewritten by hand, in-game text.
- **Live-generated content: No.** The game has no runtime AI, no network calls for content and no cloud dependency.
- **Description to paste (shown on the store page):**

> Airplane Rescue was built with AI tools. The 3D models other than the Piper J-3 Cub (made with Meshy), the work-scene,
> catalog and manual pictures, the icons and some textures (made with Claude Design), and some of the game's text
> were generated or drafted with AI and then selected and edited by the developer. The game's code was written with
> Claude Code. Sound effects and music are public-domain recordings. All repair values come from FAA and Continental
> documents. Nothing is generated while you play.

- Code tools are not part of the survey; the line above says it anyway.
- **Legal:** the paid Meshy plan covers commercial use (keep the receipt and date). The Cub is original procedural
  geometry since 2026-12-06 (backlog R2, closed), so no GPL file ships.

## itch.io
- Page setting **"Generative AI disclosure"** (Metadata): tick the AI-generated assets box and name art and text.
- Line for the description, under "Things worth knowing" (also added to `docs/itch/page.md`):

> Made with AI tools: some 3D models, pictures, icons and text were generated or drafted with AI (Meshy, Claude Design)
> and edited by me; the code was written with Claude Code. Sounds are CC0 recordings. Nothing is generated while you play.

## In the game and repo
- Title and pause menu, CREDITS: Poly Haven and ambientCG CC0 entries and a "Made with AI tools" card (added).
- `CREDITS.md`: same, plus the tool-by-asset table in `docs/PROVENANCE.md`.

## Check before submitting
1. Cub replaced (R2): done 2026-12-06. Confirm no GPL file is in the build (`python3 tools/verify_assets.py --strict`).
2. How much of the owner, radio and job text Thad rewrote by hand. If all of it, drop "text" from the Steam categories
   and the lines above.
3. Kenney/Quaternius: `CREDITS.txt` lists them. If no model comes from them, leave them out of the credits.
4. Meshy plan receipt and date filed with the project records.
5. Fill in the Steamworks survey and the itch metadata yourself; I can't submit either.
