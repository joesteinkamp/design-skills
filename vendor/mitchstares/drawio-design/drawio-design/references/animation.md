# Animation

draw.io cannot do diagram-design's reveal, step or loop playback. Its only motion is **flow animation** on an edge: `flowAnimation=1` draws marching dashes along the stroke in the draw.io viewer, in diagrams.net embeds and in exported SVG.

Use it only when it clarifies direction on one or two headline paths, and never as the only carrier of meaning: a PNG or PDF export is static. Build the edge with `d.edge(...)`, then add `flowAnimation=1;` to that edge's style in the saved file.

For step-by-step explanation in draw.io, use **pages**: one page per step, each a complete static frame, with the same layout so a reader can flip through them. Keep it to 8 steps at most, the same budget as the original's step mode.
