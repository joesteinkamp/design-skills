# Sketchy variant

draw.io has a native hand-drawn style. Add it to the cells of a finished diagram:

```python
extra = {'sketch': '1', 'curveFitting': '1', 'jiggle': '2', 'fillStyle': 'solid'}
```

Pass `extra=` to `shape()`, or post-process the saved file by adding `sketch=1;curveFitting=1;jiggle=2;` to each vertex and edge style. Use it for essays and informal posts, never for technical docs. Keep the fonts as they are: draw.io's sketch font option (`fontFamily=Architects Daughter`) is off-brand. Every connector rule still applies.
