# Fishbone / Ishikawa (root-cause)

**Best for:** structured root-cause analysis. One observed effect, causes grouped by category, sub-causes hanging off each category. The standard artefact of an incident post-mortem — use it when a reader needs to see *what was investigated*, not just the conclusion.

In draw.io the effect box and each category tag are real vertices (`node()`). The spine is a connected edge into the effect box, and each bone is a connected edge into its category tag, so a tag drags with its bone and the effect box drags with the spine. Sub-cause ticks and their labels are plain `line()` / `text()` cells.

## Layout conventions

- **Spine.** A horizontal connector (`'ink'`, 1.2px) runs left→right at the vertical centre `CY`, ending with an arrowhead into an **effect box** at the right head — the node-box pattern ([primitives-core.md](primitives-core.md)), the observed-effect statement inside:

  ```python
  effect = d.node('effect', X(HEAD), Y(272), 200, 96, 'Checkout p99 latency\n4x for 90 minutes',
                  kind='focal', tag='EFFECT', name_color='ink')
  d.edge(None, effect, src_point=(X(120), Y(CY)), entry=(0, 0.5), kind='ink', width=1.2,
         hop=False, id='spine')
  ```

  `X()` / `Y()` add the canvas offset (see *Canvas* below). A two-line effect statement goes in `name` with an explicit `\n`; both lines stay in the `node-name` role.
- **Bones.** Category lines are straight diagonals at a fixed **60°** to the spine, alternating above and below, evenly spaced along it. Each bone carries its category name at the outer end in a small tag-style box (`rx=4`, not a pill) — `node-name` role, 12px, weight 600, upper case, 0.8px stroke:

  ```python
  ty = fy - 36 if above else fy + 8          # tag sits 8px clear of the bone end
  tag = d.node(f'cat-{slug}', X(fx - 60), Y(ty), 120, 28, name, kind=None,
               fill='accent-tint' if root else 'paper', stroke='accent' if root else 'ink',
               name_color='accent' if root else 'ink', rx=4)
  d.edge(None, tag, src_point=(X(ax), Y(CY)), entry=(0.5, 1 if above else 0),
         kind='accent' if root else 'ink', width=1.2, arrow=False, hop=False, id=f'bone-{slug}')
  ```

  `ddio.edge()` always writes `edgeStyle=orthogonalEdgeStyle`, which would turn the diagonal into an L. Post-process the bone cells after building: switch them to `edgeStyle=none` (a straight connected segment; the checker accepts any explicit `edgeStyle`) and set `entryDy=8` (above) / `entryDy=-8` (below) so the bone stops 8px short of the tag, as in the original. In the same pass set the tag boxes to `strokeWidth=0.8` and `verticalAlign=middle;spacingTop=0` (`node()` top-aligns the name, which sits a few px low in a 28px box):

  ```python
  for i, cell in enumerate(d.layers['edges']):
      if '-bone-' in cell:
          gap = '8' if 'entryY=1;' in cell else '-8'
          d.layers['edges'][i] = (cell.replace('edgeStyle=orthogonalEdgeStyle', 'edgeStyle=none')
                                      .replace('entryDy=0', f'entryDy={gap}'))
  ```

- **Sub-causes.** Short horizontal ticks (32px, `'soft'`; the reference example draws them and their labels in `'muted'` 1px) branch off each bone at fixed points along its length, each with a sub-cause label in the `sublabel` role (9px mono, `'muted'`) right-aligned and ending 4px past the open end of the tick:

  ```python
  d.line(X(tx), Y(tyk), X(tx - 32), Y(tyk), color='muted', width=1, layer='edges')
  w = snap(text_width(label, 9, mono=True) + 4)
  base = tyk - 4 if above else tyk + 12        # the SVG baseline
  d.text(X(tx - 36 - w), Y(base - 12), w, 16, label, role='sublabel', color='muted', align='right')
  ```

  A 16px box centred 4px above the SVG baseline lands the glyph baseline within a pixel of the original and keeps the box on the 4px grid.
- **Diagonal exemption.** The orthogonal-elbow rule does not apply to the 60° bones — they are this type's defining grammar. The exemption covers **bones and sub-cause ticks only**; any other connector in a fishbone diagram (e.g. a callout leader, a cross-reference arrow) still uses `d.edge()` with its rounded orthogonal routing.
- **Focal rule.** Exactly one bone is the confirmed root cause: its edge is `'accent'`, and its category tag uses `'accent-tint'` fill + `'accent'` stroke + `'accent'` name. The effect box is styled the same way (`kind='focal'`: `accent-tint` fill, `accent` stroke) since it's the diagram's headline. That pair — root-cause bone and effect box — is the full 2-accent budget; every other bone, tag, and tick stays `'ink'` / `'muted'` / `'soft'`.
- **Drawing order.** draw.io's layer order is fixed by ddio (zones → edges → nodes → top), which already gives the original's order: spine, bones and ticks (edges layer) under the tag boxes and effect box (nodes layer), legend on top. Put the tick lines on `layer='edges'` so they stay under any box.
- **Legend.** The original legend is a hairline at 560, a `LEGEND` eyebrow at 576 and four samples on y=588 at fixed x positions (40 / 260 / 480 / 700). Draw it all by hand, because `d.legend()` ends its rule at `W - x` and would not share the samples' left edge: `line(X(40), Y(560), X(1400), Y(560), color='ink@0.10', width=0.8, layer='top')`, a `LEGEND` `text()` in the `eyebrow` role at `(X(40), Y(568))`, then the samples: three short `line()`s (ink 1.2 bone, accent 1.2 root cause, muted 1 sub-cause) and a 16×8 `shape()` with `accent-tint` / `accent` for the observed effect, each followed by a `node-name`-role label at the sublabel size, not bold, `'muted'`.
- **Canvas.** The original viewBox is `-40 0 1480 600`. The port uses a 1480×680 page: x shifts by +40 (viewBox origin → 0) and y by +80 for `d.title(..., eyebrow='Fishbone · Diagram Design')`. Every original coordinate is a multiple of 4, so the shifted figure stays on the 4px grid.

## Math

For a spine at `y = CY` with the effect box's left edge at `x = HEAD`, bone `k` (1-indexed, k = 1..6) attaches to the spine at:

```
attach_x(k) = HEAD - 160 - k * 160
```

Bones alternate above (`k` odd) and below (`k` even) the spine. A bone's far endpoint — where the category tag sits — is the integer-rounded 60° offset from its attach point:

```
dx = -96
dy = ∓168        (minus = above, plus = below)
far_x(k) = attach_x(k) + dx
far_y(k) = CY ∓ 168
```

The tag box is 120×28 centred on `far_x`, 8px beyond `far_y` (top at `far_y - 36` above, `far_y + 8` below).

### Pre-computed reference (5-bone layout, HEAD=1200, CY=320, original coordinates — add +40 / +80 on the canvas)

| Bone `k` | Category slot | Side | `attach_x` | `far_x, far_y` |
|---|---|---|---|---|
| 1 | first | above | 880 | 784, 152 |
| 2 | second | below | 720 | 624, 488 |
| 3 | third | above | 560 | 464, 152 |
| 4 | fourth | below | 400 | 304, 488 |
| 5 | fifth | above | 240 | 144, 152 |

A 6th bone (below) would attach at `x=80`, far endpoint `(-16, 488)`, and its category tag would run from `x=-76` to `x=44` against a viewBox that starts at `x=-40` (canvas `x=-36`: off the page, which the checker's `bounds` test fails). **Five is the ceiling at `HEAD=1200`**: to draw a 6th, widen `HEAD` *and* the page width by at least 160 each. Both have to move together — widening `HEAD` alone pushes the 200px effect box to `1360..1560` past the right edge, trading a clipped tag on the left for a clipped effect on the right. Or drop a category.

**Sub-cause ticks** sit at fractions `m/6` along the bone (`m = 2, 4` for two ticks; `m = 3` for one; `m = 2, 3, 4` for three), so their coordinates stay on the 4px grid:

```
tick_x(k, m) = attach_x(k) - 16 * m
tick_y(k, m) = CY ∓ 28 * m
```

The tick itself is a 32px horizontal line from `(tick_x, tick_y)` to `(tick_x - 32, tick_y)`; the label's right edge is at `x = tick_x - 36`, with its SVG baseline at `tick_y - 4` (above-bones) or `tick_y + 12` (below-bones). Three ticks at `m = 2, 3, 4` are only 28px apart vertically; keep their labels short.

## Complexity budget

| Limit | Rule |
|---|---|
| Max categories (bones) | 5 at `HEAD=1200`. A 6th requires a widened canvas — see Math |
| Max sub-causes per bone | 3 |
| Max sub-causes total | 18 |
| Max accent elements | 2 (root-cause bone+tag, effect box) |

The checker counts 6 boxes and 6 connectors for the 5-bone example, well inside the generic budget.

## Anti-patterns

- **More than 5 bones on the default canvas.** The 6th tag runs off the page. Widen `HEAD` and the page width together and deliberately, or split by subsystem into two fishbones.
- **Sub-causes that restate the category.** A "Deploy" bone with a sub-cause labeled "deployment issue" adds a node without adding information.
- **A bone with zero sub-causes.** An empty category is a placeholder, not a finding — delete the bone or don't draw it until there's something under it.
- **Accenting more than one root cause.** If two categories are both confirmed, that's two diagrams (or a merged cause) — not two accent bones. The 2-accent budget is load-bearing for the "this is the answer" signal.
- **Using fishbone for a sequence of failures.** A chain of things that happened in order is a timeline or sequence diagram — fishbone is for causes of *one* effect, not a chronology.
- **Pasting in the classic 6M template (Man/Machine/Material/Method/Measurement/Environment) with empty categories.** Name categories from the actual investigation, not a generic checklist waiting to be filled in later.
- **Effect box phrased as a solution.** "Add a p99 alert" is a fix, not an observed effect. The box states what was seen — a symptom, a measurement, an incident — never the remedy.
- **Leaving bones orthogonal.** Forgetting the `edgeStyle=none` post-process turns every bone into an L-shaped elbow and destroys the type's grammar.
- **Drawing bones with `line()`.** It works visually, but the tag then no longer drags with its bone. Use a connected edge into the tag.

## Checker notes

- `WARN focal accent outlines 3 boxes` is expected for the reference example: the root-cause tag, the effect box, and the legend's 16×8 observed-effect swatch all carry an `accent` stroke. The swatch is a key, not a third accent element; the diagram itself still uses exactly two.

## What draw.io cannot reproduce

- **Letter-spacing.** The `EFFECT` tag (0.08em) and the `LEGEND` eyebrow (0.18em) render untracked.
- **Edge-to-edge attachment.** Bones start at a free point on the spine rather than being connected to it, so dragging the spine does not drag the bones. Dragging a tag moves only the bone's far end (the angle changes; the attach point stays).
- **Sub-cause grouping.** Ticks and labels are free cells; moving a category does not move its sub-causes. Select the bone, tag, ticks and labels together (or group them in draw.io) before moving a category.
- **Line spacing.** The two-line effect statement uses draw.io's 1.2 line height (~14px at 12px) instead of the original's 16px baseline step.
- **Full editorial variant.** The original's `example-fishbone-full.html` (container framing, three summary cards, footer) is not ported yet; `d.card()` can build the cards under the figure.

## Examples

- `examples/example-fishbone.drawio` — minimal light. Checkout p99 latency incident, 5 categories, Data confirmed as root cause.
- `examples/example-fishbone-dark.drawio` — minimal dark, same data.
- `examples/src/fishbone.py` — the generator for both (`cd examples/src && python3 fishbone.py`).

The original HTML examples remain in the source skill: `assets/example-fishbone.html`, `assets/example-fishbone-dark.html` and `assets/example-fishbone-full.html` (full editorial, not yet ported).
