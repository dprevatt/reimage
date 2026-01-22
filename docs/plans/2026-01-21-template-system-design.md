# Template System Design

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a template-based graphics generation system to ReImage that lets users quickly create logos, social media graphics, brand assets, and decorative patterns with moderate customization, then either export directly or send to projects for further processing.

---

## Overview & Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Template System                       │
├─────────────────────────────────────────────────────────┤
│  Template Library          Template Editor               │
│  ┌─────────────────┐      ┌─────────────────────────┐   │
│  │ Browse/Search   │ ──▶  │ Preview Canvas          │   │
│  │ Categories      │      │ Property Panel          │   │
│  │ Thumbnails      │      │ Layer Controls          │   │
│  └─────────────────┘      └─────────────────────────┘   │
│                                    │                     │
│                           ┌────────┴────────┐           │
│                           ▼                 ▼           │
│                    Quick Export      Send to Project    │
│                    (PNG/SVG/PDF)     (existing tools)   │
└─────────────────────────────────────────────────────────┘
```

**Core Components:**
- **Template Definition Format** - JSON schema defining layers, editable properties, and constraints
- **Template Renderer** - Python service that renders templates to SVG/PNG
- **Template Editor UI** - React component for previewing and customizing
- **Template Library** - Bundled templates organized by category

---

## Template Definition Format

Each template is a JSON file with embedded SVG and editable properties:

```json
{
  "id": "logo-minimal-icon-text",
  "name": "Minimal Icon + Text",
  "category": "logos",
  "tags": ["minimal", "modern", "tech"],
  "canvas": {
    "width": 400,
    "height": 200,
    "background": "#ffffff"
  },
  "layers": [
    {
      "id": "icon",
      "type": "svg",
      "content": "<svg>...</svg>",
      "position": { "x": 40, "y": 50 },
      "size": { "width": 100, "height": 100 },
      "visible": true,
      "editable": {
        "fill": { "type": "color", "default": "#3B82F6" },
        "position": true,
        "size": { "min": 50, "max": 200 }
      }
    },
    {
      "id": "company-name",
      "type": "text",
      "content": "Company",
      "position": { "x": 160, "y": 85 },
      "style": {
        "fontFamily": "Inter",
        "fontSize": 48,
        "fontWeight": 700,
        "fill": "#1F2937"
      },
      "editable": {
        "content": true,
        "fill": { "type": "color" },
        "fontSize": { "min": 24, "max": 72 },
        "fontFamily": { "options": ["Inter", "Roboto", "Poppins", "Playfair Display"] }
      }
    }
  ]
}
```

**Key Concepts:**
- **Layers** - Ordered stack of SVG elements or text
- **Editable properties** - Define what users can change and constraints
- **Canvas** - Overall dimensions and background (can be transparent)

---

## Backend Template Service

**New Python Module: `reimage/core/templates.py`**

```python
# Core classes
class Template:
    """Load and manipulate template definitions."""
    id: str
    name: str
    category: str
    canvas: CanvasConfig
    layers: list[Layer]

    @classmethod
    def load(cls, template_id: str) -> "Template"

    def customize(self, overrides: dict) -> "Template"
    def render_svg(self) -> str
    def render_png(self, scale: float = 1.0) -> bytes

class TemplateLibrary:
    """Browse and search available templates."""

    def list_categories() -> list[str]
    def list_templates(category: str = None) -> list[TemplateSummary]
    def search(query: str, tags: list[str] = None) -> list[TemplateSummary]
    def get(template_id: str) -> Template
```

**API Endpoints (new router: `reimage/api/routes/templates.py`):**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/templates` | GET | List all templates (with optional category filter) |
| `/templates/categories` | GET | List available categories |
| `/templates/{id}` | GET | Get template definition |
| `/templates/{id}/preview` | GET | Get thumbnail preview |
| `/templates/{id}/render` | POST | Render with customizations → returns PNG/SVG |
| `/templates/{id}/to-project` | POST | Render and add to a project |

**Template Storage Location:**
```
reimage/
  templates/
    manifest.json        # Index of all templates
    logos/
      minimal-icon-text.json
      monogram-circle.json
    social/
      instagram-post.json
```

---

## Frontend Template Editor

**New React Components:**

```
web/src/components/templates/
  TemplateLibrary.tsx      # Browse/search templates grid
  TemplateEditor.tsx       # Main editor with preview + controls
  TemplatePreview.tsx      # Live SVG preview canvas
  PropertyPanel.tsx        # Edit colors, text, fonts, sizes
  LayerList.tsx            # Toggle layer visibility
  ExportDialog.tsx         # Export format/size options
```

**Template Editor Layout:**

```
┌──────────────────────────────────────────────────────────────┐
│  ← Back to Library          "Minimal Icon + Text"    [Export]│
├────────────────────────────────────┬─────────────────────────┤
│                                    │  Properties             │
│                                    │  ───────────            │
│                                    │  Company Name           │
│         [ Live Preview ]           │  [_______________]      │
│                                    │                         │
│           🏔️ Company               │  Colors                 │
│                                    │  Icon: [■] #3B82F6      │
│                                    │  Text: [■] #1F2937      │
│                                    │  Background: [■] #FFF   │
│                                    │                         │
│                                    │  Typography             │
│                                    │  Font: [Inter    ▼]     │
│                                    │  Size: [────●────] 48   │
│                                    │                         │
│                                    │  Layers                 │
│                                    │  ☑ Icon                 │
│                                    │  ☑ Company Name         │
├────────────────────────────────────┴─────────────────────────┤
│  [Quick Export ▼]                      [Send to Project ▼]   │
└──────────────────────────────────────────────────────────────┘
```

**User Flow:**
1. Browse template library → select template
2. Editor opens with live preview
3. Modify properties in right panel → preview updates instantly
4. Export directly OR send to project for further processing

---

## Initial Template Library

**Starter Templates (19 total):**

**Logos (6 templates):**
- Minimal Icon + Text (horizontal)
- Minimal Icon + Text (stacked)
- Monogram Circle
- Wordmark with Underline
- Badge/Emblem Style
- Abstract Geometric Mark

**Social Media (5 templates):**
- Instagram Post (1080×1080)
- Instagram Story (1080×1920)
- Twitter/X Header (1500×500)
- YouTube Thumbnail (1280×720)
- LinkedIn Banner (1584×396)

**Brand Assets (4 templates):**
- App Icon (with safe zones)
- Favicon Set (multi-size)
- Business Card (standard size)
- Simple Letterhead

**Abstract/Decorative (4 templates):**
- Geometric Pattern (tileable)
- Gradient Background
- Minimal Line Art Frame
- Dot Grid Pattern

**Icon Library:**
Bundle 30-50 simple SVG icons (shapes, arrows, common symbols) from Lucide or Heroicons (MIT licensed).

---

## Integration, Testing & Error Handling

**Integration with Existing System:**

- "Send to Project" creates a rendered PNG in the project's `originals/` folder
- Rendered images can then use all existing tools (bg remove, color replace, vectorize, etc.)
- Template history saved in project metadata for re-editing later

**Error Handling:**

| Scenario | Handling |
|----------|----------|
| Invalid template JSON | Validate on load, skip with warning in library |
| Missing font | Fall back to system sans-serif, show warning |
| Render failure | Return error message, don't create partial files |
| Oversized export | Limit max dimensions (e.g., 4096×4096) |

**Testing Strategy:**

```
tests/core/test_templates.py
  - test_load_template()
  - test_customize_template()
  - test_render_svg()
  - test_render_png()
  - test_template_library_search()

tests/api/test_templates_api.py
  - test_list_templates()
  - test_get_template()
  - test_render_with_customizations()
  - test_send_to_project()
```

**Dependencies to Add:**
- `cairosvg` - SVG to PNG rendering
- `svgwrite` - Programmatic SVG generation (for text layers)

---

## Future Enhancements

Once the template system is working, we can layer on:
- **AI Generation** - Generate logos from prompts, feed into template system for refinement
- **Programmatic Vectors** - Generate patterns/shapes algorithmically
- **User Templates** - Let users save customized templates
- **Template Marketplace** - Share/download community templates
