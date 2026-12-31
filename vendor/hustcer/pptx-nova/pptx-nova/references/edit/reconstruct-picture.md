# Reconstruct a picture in its original deck

Use this workflow when an existing PPTX contains a flattened slide region and the user wants
editable objects back in the same position. Select one picture by its one-based slide number and
the stable OOXML shape ID from `xdoc pptx inspect`. Prefer a user-supplied selection when several
pictures match the request.

The macOS arm64 path accepts an embedded, upright, rectangular PNG or JPEG on a visible slide.
The picture must sit entirely on the slide. Its visible crop must align to image pixels, have the
same aspect ratio as the displayed frame, and be opaque. A picture inside a group, a placeholder,
a linked picture, a mask or visual effect, and a picture referenced by animation or a connector
require a separate edit. Existing groups, timing and shared assets outside the target can remain.
At least one frame dimension must be 72 points or greater so the local rehearsal can retain
the original display scale, and neither may exceed 2,016 points. The selected xdoc runtime
must advertise `reorder-shape` in its patch schema. Prepare checks this before creating a run.

## Prepare and build

```bash
node <skill-root>/scripts/cli/reconstruction/in-place.mjs prepare \
  --source <original.pptx> --slide 1 --shape-id 5 --run-dir <new-run-dir>
```

The command captures the original PPTX and visible image crop in a private run. Review that crop
and its OCR evidence. Copy the returned draft under `reconstruction/` to `plan.json`, then
follow the [reviewed reconstruction plan](../create/image-reconstruction.md#build-the-reviewed-plan).
Choose the required editable objects and record any unresolved source facts. Include at least one
native non-picture object such as text, a shape, a table or a chart. Keep plan assets in `reconstruction/`.

```bash
node <skill-root>/scripts/cli/reconstruction/in-place.mjs build \
  --run-dir <run-dir> --plan <run-dir>/reconstruction/plan.json
```

The raster mode keeps the selected picture ID and extent, writes the clean pixels into a separate
image while preserving the native crop, and inserts the editable objects directly above it.
The native mode inserts a native background and the recovered objects into the picture's original
slot, then removes the picture. The edit stays below every shape that was above the original.
The build normalizes the [Edit Contract](edit-contract.md), records native dry-run and semantic
diff, and compares OPC parts, retained shape trees, relationships, timing and the render outside
the selected frame. Unwatermarked rendering must be authorized.

## Review and publish

Review both slide previews and the selected region. Confirm that the restored objects are usable,
that their layering matches the reference, and that any remaining image content is acceptable.
Use the actual candidate for a PowerPoint open or edit probe when the requested delivery
requires it. Copy the returned review draft, preserve its digests, set `status` to `accepted`,
and record the observed evidence in `basis`. Resolve every reported candidate finding and keep
every accepted limitation in the review. When the plan requires Office checks, record the actual
in-place candidate's observations and edited copy in `officeEvidence`, using the
[Office evidence format](../create/image-reconstruction.md#finalize). For an edit probe, use the
scoped Office review and include the one-based original deck slide as `sourceSlide` in its page entry.

```bash
node <skill-root>/scripts/cli/reconstruction/in-place.mjs finalize \
  --run-dir <run-dir> --plan <run-dir>/reconstruction/plan.json \
  --build <in-place-build.json> --review <review.json> --output <new.pptx>
```

Finalization rechecks the original source, the relocated objects, the Edit Contract and the
render evidence before publishing to a fresh path. A published result has `published: true`.
Its recovery status is `complete` when all requirements were met or `partial` when limitations
were accepted. Keep its delivery evidence with the run.
