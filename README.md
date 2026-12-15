# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/akuntestinger/deny-everything-golden-retriever/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/akuntestinger/deny-everything-golden-retriever/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

A flat editorial cartoon drawn entirely in code: a golden
retriever sits enthroned, chest puffed and chin up, on the exploded
fluff of a sofa cushion — crooked fluff crown, one clump stuck to its
nose, half-lidded side-eye, smug closed smirk — pretending absolutely
nothing happened. The two torn halves of the mustard-striped cushion
burst out to either side, zipper and all, while stuffing drifts
through the air and litters the floor. No text: the denial is all in
the face.

## Run

```sh
python3 main.py            # writes /output/entry.png (1024x1024 PNG)
python3 main.py out.png    # or pass an explicit output path
```

Requires Python 3 only (standard library; it carries its own tiny
rasterizer). Rendering is deterministic (fixed seed): drawn at
2048x2048, downscaled to 1024x1024. If `/output` is not
writable, it falls back to `./entry.png`.

`preview.png` is a sample of the generated entry.
