#!/usr/bin/env python3
"""Keyword classifier: design relevance + primary category for a skill.

classify(name, description, path, body) -> (primary_category or None, tags[])
None means "not design-related" (dropped).
"""
import re

# Ordered: first strong match wins for primary. Each entry: (category, [patterns]) matched against
# name+description+path (weighted x3) and body head (x1).
CATS = [
    ("decks-presentations", r"\b(slides?|slide ?decks?|decks?|presentations?|pptx|powerpoint|keynote|google slides|reveal\.?js|marp|slidev|pitch ?decks?)\b"),
    ("video-motion", r"\b(video|remotion|animations?|animated|motion graphics|motion design|after effects|lottie|gsap|manim|storyboards?|explainer video|hyperframes?|ffmpeg|reels?|tiktok video|youtube video)\b"),
    ("icons", r"\b(icons?|iconography|lucide|heroicons|phosphor icons|favicons?|emoji set)\b"),
    ("illustration", r"\b(illustrations?|illustrator|drawings?|sketches|hand[- ]drawn|cartoons?|comics?|manga|character design|vector art|doodles?|watercolou?r)\b"),
    ("branding-logo", r"\b(logos?|logotype|brand identity|branding|brand guidelines?|brand kit|brand voice|visual identity|wordmark)\b"),
    ("typography", r"\b(typography|typefaces?|fonts?|type scale|kerning|font pairing|lettering)\b"),
    ("color", r"\b(colou?r palettes?|colou?r schemes?|colou?r theory|oklch|colou?r contrast|palette generat)\b"),
    ("image-generation", r"\b(image generation|generate images?|text[- ]to[- ]image|midjourney|stable diffusion|dall[- ]?e|flux|nano[- ]?banana|imagen|gpt[- ]image|comfyui|ai art|image prompts?|seedream|ideogram|recraft)\b"),
    ("photo-editing", r"\b(photo editing|photoshop|retouch|background removal|remove background|image editing|upscal|lightroom|photo filters?)\b"),
    ("data-visualization", r"\b(charts?|charting|data ?vi[sz]|visuali[sz]ations?|d3\.?js|plotly|recharts|echarts|vega|dashboards?|infographics?|graphs?)\b"),
    ("diagrams", r"\b(diagrams?|mermaid|excalidraw|plantuml|flowcharts?|draw\.io|drawio|architecture diagram|sequence diagram|whiteboard|tldraw|graphviz|mind ?maps?)\b"),
    ("3d", r"\b(3d|three\.?js|blender|webgl|r3f|react[- ]three|spline|unity|unreal|shaders?|glsl|gltf)\b"),
    ("creative-coding", r"\b(generative art|creative coding|p5\.?js|processing sketch|algorithmic art|canvas art|touchdesigner|shader art|svg art|pixel art|ascii art)\b"),
    ("game-art", r"\b(game art|sprites?|sprite ?sheets?|tilesets?|game assets?|game ui)\b"),
    ("accessibility", r"\b(accessibility|accessible|a11y|wcag|aria|screen readers?|alt[- ]text|inclusive design|color ?blind)\b"),
    ("design-system", r"\b(design systems?|design tokens?|tokens?\.json|component library|style ?guides?|storybook|shadcn|radix|material design|theme tokens|ui kit|figma variables)\b"),
    ("design-tools", r"\b(figma|figjam|sketch app|penpot|canva|framer|adobe|affinity|webflow|pencil\.dev|paper\.design|google stitch|stitch)\b"),
    ("ux-research", r"\b(user research|ux research|usability tests?|usability testing|interviews?|personas?|journey maps?|survey|research synthesis|jobs[- ]to[- ]be[- ]done|jtbd|card sort|affinity map)\b"),
    ("ux-writing", r"\b(ux writing|ux copy|microcopy|content design|ui copy|button labels|error messages?|voice and tone)\b"),
    ("ux-audit-critique", r"\b(ux audit|design audit|heuristic|critique|design review|ui review|ux review|nielsen|usability audit|design feedback|anti[- ]?slop|ai slop|polish)\b"),
    ("handoff-spec", r"\b(design handoff|handoff|redlines?|design specs?|dev handoff|figma to code|design to code|design-to-code)\b"),
    ("prototyping", r"\b(prototypes?|prototyping|wireframes?|wireframing|mockups?|lo[- ]fi|hi[- ]fi|clickable)\b"),
    ("mobile-design", r"\b(ios design|android design|mobile app design|mobile ui|swiftui|human interface guidelines|hig|jetpack compose|react native ui|flutter ui)\b"),
    ("email-design", r"\b(email templates?|html emails?|newsletter design|mjml|react email)\b"),
    ("document-design", r"\b(pdf|docx|word documents?|resumes?|cv design|brochures?|print design|posters?|flyers?|reports? design|typst|latex design|letterhead|invoice design)\b"),
    ("social-graphics", r"\b(social media graphics?|thumbnails?|og images?|open graph|instagram|banners?|carousels?|social cards?|memes?|youtube thumbnails?|linkedin posts? images?|ad creatives?)\b"),
    ("web-design", r"\b(landing pages?|websites?|web design|hero sections?|portfolio sites?|marketing site|homepage)\b"),
    ("ui-quality", r"\b(frontend[- ]design|front[- ]end design|ui design|ui/ux|ux/ui|user interfaces?|beautiful ui|visual design|aesthetics?|tailwind|css|layout|responsive|spacing|ui components?|react components?|interface design|frontend|front-end|web ui|glassmorphism|neumorphism|brutalis[mt]|dark mode|animations? css|micro-?interactions?)\b"),
    ("design-ops", r"\b(design ops|designops|design critique sessions?|design sprint|design leadership|design okr|design team)\b"),
    ("product-design", r"\b(product design|ux design|user experience|information architecture|user flows?|interaction design|service design|design thinking)\b"),
]
CATS = [(c, re.compile(p, re.I)) for c, p in CATS]

# Strong signals the skill is design-related at all.
DESIGN_GATE = re.compile(
    r"\b(design|designer|ui|ux|visual|aesthetic|figma|slides?|presentation|deck|pptx|video|animation|motion|"
    r"illustrat|icons?|svg|logo|brand|typograph|fonts?|colou?r|palette|image|photo|graphic|chart|diagram|"
    r"infographic|3d|blender|three\.js|art\b|artwork|creative|poster|thumbnail|landing page|website|css|tailwind|"
    r"frontend|front-end|layout|wireframe|prototype|mockup|accessib|a11y|wcag|persona|usability|user research|"
    r"canva|sketch|penpot|storyboard|comic|sprite|render|style ?guide|theme|beautiful|polish|remotion|manim|"
    r"excalidraw|mermaid|microcopy|copywriting|ux writing|journey map|component)\b", re.I)

# Things that look design-ish by keyword but usually aren't.
NEGATIVE = re.compile(
    r"\b(database schema design|api design|system design interview|schema design|software architecture|"
    r"test design|circuit design|pcb|protein design|drug design|experimental design)\b", re.I)

def classify(name, description, path="", body=""):
    head = f"{name or ''} {description or ''} {path or ''}"
    body_head = (body or "")[:4000]
    if NEGATIVE.search(head) and not re.search(r"\b(ui|ux|visual|figma|slides?)\b", head, re.I):
        return None, []
    gate_head = DESIGN_GATE.findall(head)
    gate_body = DESIGN_GATE.findall(body_head)
    if not gate_head and len(gate_body) < 6:
        return None, []
    scores = {}
    for c, rx in CATS:
        s = 3 * len(rx.findall(head)) + 0.3 * min(len(rx.findall(body_head)), 10)
        if s:
            scores[c] = s
    if not scores:
        return None, []
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    primary = ranked[0][0]
    # require some head-level evidence or strong body evidence
    if ranked[0][1] < 1.5:
        return None, []
    tags = [c for c, s in ranked[1:6] if s >= 1.5]
    return primary, tags
