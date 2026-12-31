// Category keys and labels. Mirrors LABEL in scripts/stats.py; test/server.test.mjs fails if they drift.
export const CATEGORIES = {
  "ui-quality": "UI quality & frontend craft",
  "design-system": "Design system adherence & tokens",
  "decks-presentations": "Decks & presentations",
  "video-motion": "Video & motion",
  illustration: "Illustration",
  icons: "Icons",
  typography: "Typography",
  color: "Color",
  "branding-logo": "Branding & logos",
  "image-generation": "Image generation",
  "photo-editing": "Photo & image editing",
  "data-visualization": "Data visualization & dashboards",
  diagrams: "Diagrams & whiteboards",
  "3d": "3D & WebGL",
  "creative-coding": "Creative coding & generative art",
  "game-art": "Game art & sprites",
  accessibility: "Accessibility",
  "design-tools": "Design tools (Figma, Canva, Penpot…)",
  "ux-research": "UX research",
  "ux-writing": "UX writing & content design",
  "ux-audit-critique": "UX audit, critique & review",
  "handoff-spec": "Handoff & design-to-code",
  prototyping: "Prototyping & wireframes",
  "mobile-design": "Mobile design",
  "email-design": "Email design",
  "document-design": "Documents, PDFs & print",
  "social-graphics": "Social graphics & ad creatives",
  "web-design": "Web & landing pages",
  "design-ops": "Design ops & leadership",
  "product-design": "Product & UX design",
  "other-design": "Other design",
} as const;

export type Category = keyof typeof CATEGORIES;
export const CATEGORY_KEYS = Object.keys(CATEGORIES) as [Category, ...Category[]];

// A row of catalog.json, external.json or index-all.json. The long tail omits empty fields.
export interface Skill {
  id: string;
  name: string;
  description?: string | null;
  source_url: string;
  primary_category: Category;
  score: number;
  tier: "best" | "longtail";
  vendored: boolean;
  repo?: string | null;
  path?: string | null;
  commit_sha?: string | null;
  stars?: number | null;
  installs?: number | null;
  license?: string | null;
  platform?: string | null;
  site?: string | null;
  mentions?: string[] | null;
  quality?: number | null; // 1-5, curated skills only
  reason?: string | null; // why a curated skill isn't vendored
  vendored_path?: string | null;
}
