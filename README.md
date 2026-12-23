# Show me the hole

An OpenClaw skill for one small, common problem: a push-in cover plug is missing and you're left with an empty hole.

You show the agent the hole. It asks one question ("About how wide is the hole, in mm?"), checks a stock list first, and either names a part to buy or writes a custom plug model (`plug.scad`) you can print. Either way, it writes a fit record (`fit.json`). Anyone can rebuild the same plug from that record alone, without the photo and without another design conversation.

Entry for the DEV OpenClaw Challenge: Round 2 (track: A Clawmas Miracle), team "Meet me in the Jar".

## Demo

Video (60 s, screen only, no audio): [`demo/show-me-the-hole.mp4`](demo/show-me-the-hole.mp4)

![Owner A and Owner B plugs, rendered from the same fit record](demo/endcard.png)

## Try it

Copy `skills/show-me-the-hole/` into your OpenClaw skills folder, then send your agent a photo of the hole and ask "what should go in the empty hole?"

Or run the tool directly from `skills/show-me-the-hole/`:

```sh
cd skills/show-me-the-hole
python3 -B fit.py decide --fixture my-shelf --d 4 --d-source "about 4 mm, user estimate" --out build/a
python3 -B fit.py decide --fixture example-3.5 --example --d 3.5 --d-source "example value" --out build/x
python3 -B fit.py rebuild --record build/x/fit.json --out build/b
python3 -B -m unittest test_fit
```

If OpenSCAD is installed, the tool also renders `plug.stl`; otherwise the record notes that no STL was made.

## What is and isn't tested

- Tested: the buy-or-make decision, the fit record, and a second owner rebuilding byte-identical `plug.scad` and `plug.stl` from the record alone (3.5 mm example; stem measured 3.5 x 3.5 mm from the STL).
- Not tested: whether a printed plug physically fits a real hole. Every record says `fit_status: untested` until someone pushes a printed plug in.
- Cosmetic cover plugs only. Not for anything load-bearing.

## Files

- `skills/show-me-the-hole/SKILL.md`: agent instructions
- `fit.py`: decide and rebuild
- `plug.scad`: parametric plug, hole diameter `d` is the only input
- `stock.json`: stock parts checked before printing
- `test_fit.py`: tests

## License

MIT. See [LICENSE](LICENSE).
