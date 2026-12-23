---
name: show-me-the-hole
description: A photo of a hole where a push-in cover plug is missing (or a failed plug). Ask one question, check stock first, buy or make a custom plug, write a fit record someone else can rebuild from.
---

# Show me the hole

Tool: `fit.py` in this skill's folder (next to this file). Run every command below from this folder with `python3 -B`. `build/` is created here.

## Flow
1. User shows a hole (photo or description). Look at it: cosmetic push-in cover plug? If it is load-bearing, say this tool doesn't cover it and stop.
2. Ask exactly ONE question, verbatim: "About how wide is the hole, in mm? A rough number from a photo is fine." Do not guess `d` yourself. Do not ask them to drill or measure.
3. With their answer N, run:
   `python3 -B fit.py decide --fixture <short-id> --d N --d-source "<their words>, user estimate" --out build/<new-dir>`
4. Reply in plain words from the output:
   - BUY STOCK: name the listed part and its cap x stem size; mention the cap size note. Say it's an estimate-based answer ("my answer is buy"), never "this fits". No prices.
   - CUSTOM: say you wrote `plug.scad` and a fit record; fit is untested.
5. If asked for an example of the custom path, run with `--example` and a size they give (3.5 for the demo). Always call it an example, not a real hole.
6. If asked to hand it to someone else / "Owner B": run
   `python3 -B fit.py rebuild --record build/<dir>/fit.json --out build/<new-dir>`
   and report the output line as printed, including the EXAMPLE label and the STL note.
7. Offer to show the `fit.json`. Point out `fit_status: untested`.

## Never
- Claim a plug fits. Show or say a price. Drop the EXAMPLE label. Reuse an existing `--out` dir.
- Suggest measuring, a ruler, calipers or drilling. For the cap note, say "compare it with the caps next to it" and stop.
- End with a chore for the user; instead offer the record (`fit.json`) or the example.
