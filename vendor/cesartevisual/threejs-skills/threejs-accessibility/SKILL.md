---
name: threejs-accessibility
description: "Make Three.js interactions usable with keyboards, assistive technology, reduced motion, and non-3D fallbacks."
---

# Accessible 3D Experiences

Identify what the view communicates or lets users do. Hide decorative scenes from assistive technology. Give meaningful scenes an accessible name and expose essential information in HTML.

Use native HTML controls and status text backed by the same state as the scene. Expose configurator options and selected values in HTML. Provide a table or text summary for a chart.

Implement visible focus, logical tab order, keyboard alternatives for rotate/zoom/reset/select, and an escape from captured interaction. Avoid hijacking page keys when focus is outside the viewer. Pointer-only drag should have an alternative when needed to accomplish the task.

Apply prefers-reduced-motion at startup and when the preference changes. Remove nonessential camera travel, parallax, auto-rotation, and flashing; offer stable states and pause controls. Use contrast, text labels, and shape in addition to color.

Provide useful loading, failure, and unsupported-device HTML. Limit announcements to meaningful state changes. Test with keyboard alone, browser zoom, reduced motion, a screen reader where available, and WebGL unavailable. Report untested assistive technology explicitly.

Use the [WCAG quick reference](https://www.w3.org/WAI/WCAG22/quickref/) and check installed viewer APIs for focus and control hooks.
