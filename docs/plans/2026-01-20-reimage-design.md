# ReImage Design Document

## Overview

ReImage is an image processing tool for creating and refining logos for Claude Code projects. It provides both a CLI for quick operations and scripting, and a web dashboard for visual editing and project management.

## Goals

- Process images without needing professional design skills
- Remove backgrounds from logos and icons
- Convert between image formats (including PNG→SVG vectorization)
- Apply consistent brand colors across project logos
- Organize images by project with edit history

## Non-Goals

- AI image generation from text descriptions (use external tools, then import)
- Photo editing features (cropping, filters, retouching)
- Collaborative/multi-user features

## Tech Stack

| Layer | Technology |
|-------|------------|
| Processing engine | Python, Pillow, rembg, vtracer |
| CLI | Typer |
| Web API | FastAPI |
| Frontend | React |
| Storage | Local filesystem (JSON + files) |

## Architecture

```
reimage/
├── reimage/              # Python package
│   ├── core/             # Processing engine
│   │   ├── background.py # Background removal (rembg + cloud fallback)
│   │   ├── color.py      # Color manipulation
│   │   ├── convert.py    # Format conversion
│   │   ├── vectorize.py  # PNG→SVG tracing
│   │   └── pipeline.py   # Chain operations together
│   ├── cli/              # Typer CLI commands
│   ├── api/              # FastAPI web API
│   └── storage/          # Project/image persistence
├── web/                  # React frontend
│   ├── components/       # UI components
│   ├── pages/            # Dashboard, editor views
│   └── hooks/            # API integration
├── models/               # Local AI models (rembg)
└── projects/             # User's saved projects/images
```

Both CLI and web API share the same processing engine, ensuring consistent behavior.

## Core Features

### Background Removal

Two-tier system:

1. **Primary (local)**: rembg with u2net model
   - Fast, private, works offline
   - Good for clean logos and simple backgrounds
   - Returns confidence score with each result

2. **Fallback (cloud)**: Remove.bg API or similar
   - Triggered when local confidence is below threshold (default 70%)
   - Better for complex images, hair, fine transparency
   - Requires API key configuration

### Color Manipulation

| Feature | Description |
|---------|-------------|
| Color replace | Change specific colors or color ranges to new values |
| Hue/saturation shift | Rotate colors around the color wheel |
| Brand palette matching | Snap image colors to a defined palette |
| Variation generator | Auto-create color variants from one image |
| Duotone | Map image to two colors for stylized effect |
| Grayscale/invert | Standard transformations |

### Format Conversion

**Supported formats**: PNG, JPG, WebP, SVG, ICO, GIF, BMP, TIFF, AVIF, HEIC, PDF, EPS, raw camera formats

**Libraries**:
- Pillow: Primary raster conversion
- pillow-heif: HEIC/AVIF support
- cairosvg: SVG rasterization
- pdf2image + img2pdf: PDF handling
- rawpy: Camera raw formats

### Vectorization (PNG→SVG)

Uses vtracer for smart tracing:
- Auto-detects optimal settings based on image content
- Preserves colors (configurable precision)
- Handles gradients reasonably well
- Adjustable curve smoothing

## CLI Interface

```bash
# Background removal
reimage bg remove <input> [output]
reimage bg remove --cloud <input>       # Force cloud API

# Format conversion
reimage convert <input> <format>
reimage vectorize <input> [output.svg]  # PNG→SVG

# Color operations
reimage color replace <input> <from> <to>
reimage color palette <input> --apply palette.json
reimage color variations <input> --count 6

# Batch operations
reimage batch bg remove ./logos/
reimage batch convert ./images/ webp --quality 85

# Pipeline (chain operations)
reimage pipe input.png \
  --bg-remove \
  --color-replace "#FF0000" "#0066CC" \
  --output logo.png

# Project management
reimage project create my-logo
reimage project list
```

**CLI Features**:
- Auto-detects output format from filename
- `--dry-run` flag to preview operations
- `--verbose` for detailed processing info
- Config file (`~/.reimage.toml`) for defaults and API keys

## Web Dashboard

### Dashboard View

```
┌─────────────────────────────────────────────────────────────┐
│  ReImage                    [Projects ▼]  [Settings]  [?]   │
├──────────────┬──────────────────────────────────────────────┤
│              │                                              │
│  Projects    │   Project: claude-code-logos                 │
│  ──────────  │   ┌─────────────────────────────────────┐   │
│  > claude-   │   │ [+ Upload]  [Batch ▼]  [Filter ▼]   │   │
│    code-     │   ├─────────────────────────────────────┤   │
│    logos     │   │ ┌───┐ ┌───┐ ┌───┐ ┌───┐ ┌───┐      │   │
│  > personal  │   │ │img│ │img│ │img│ │img│ │img│      │   │
│  > icons     │   │ └───┘ └───┘ └───┘ └───┘ └───┘      │   │
│              │   │  logo  logo  icon  badge variant    │   │
│  History     │   │  v1    v2                           │   │
│  ──────────  │   └─────────────────────────────────────┘   │
│  Today       │                                              │
│  Yesterday   │   [Selected: 2 images]                       │
│  ...         │   [Remove BG] [Change Color] [Convert] [...]│
│              │                                              │
└──────────────┴──────────────────────────────────────────────┘
```

**Dashboard Features**:
- Project sidebar for organizing images by Claude Code repo
- Grid view with thumbnails and quick-select for batch operations
- Action bar appears when images selected
- History panel for recent edits
- Drag-and-drop upload

### Editor View

```
┌─────────────────────────────────────────────────────────────┐
│  ← Back to Project          logo-v1.png         [Export ▼]  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────┐  ┌──────────────────┐ │
│  │                                 │  │ Tools            │ │
│  │                                 │  │ ────────────────  │ │
│  │                                 │  │ ○ Background     │ │
│  │       [ Live Preview ]          │  │   [Remove]       │ │
│  │                                 │  │   Confidence: 94%│ │
│  │                                 │  │                  │ │
│  │                                 │  │ ○ Colors         │ │
│  │                                 │  │   [Replace...]   │ │
│  │                                 │  │   [Palette...]   │ │
│  └─────────────────────────────────┘  │   [Variations]   │ │
│                                       │                  │ │
│  ┌─────────────────────────────────┐  │ ○ Transform      │ │
│  │ History: Original → BG Removed  │  │   [Vectorize]    │ │
│  │          → Color #FF0→#00F      │  │   [Resize]       │ │
│  └─────────────────────────────────┘  └──────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Editor Features**:
- Live preview of changes before applying
- Non-destructive editing (original always preserved)
- History timeline with click-to-revert
- Side-by-side before/after toggle
- Collapsible tool panels
- Export with format, quality, and dimension options

## Brand Palette System

### Palette Management

```
┌─────────────────────────────────────────────────────────────┐
│  Settings > Brand Palettes                                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  My Palettes                                                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ claude-code-dark    [■ ■ ■ ■ ■]    [Edit] [Delete]  │   │
│  │ claude-code-light   [■ ■ ■ ■ ■]    [Edit] [Delete]  │   │
│  │ minimal-mono        [■ ■ ■]        [Edit] [Delete]  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  [+ Create Palette]  [Extract from Image]  [Import JSON]   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Palette Features**:
- Create manually with color picker
- Extract dominant colors from existing images
- Import/export as JSON
- Link palettes to projects
- Apply palette to snap image colors

**Variation Generator**:
- Constrain variations to palette colors
- Generate complementary schemes (analogous, triadic, etc.)
- Create light/dark mode pairs automatically
- Output as separate files or preview grid

## Configuration

**Config file**: `~/.reimage.toml`

```toml
[general]
default_project = "claude-code-logos"
output_quality = 90
auto_backup = true

[background]
local_model = "u2net"
cloud_fallback = true
cloud_threshold = 70
cloud_provider = "remove.bg"

[api_keys]
remove_bg = "your-key-here"

[vectorize]
color_precision = 6
curve_smoothing = "medium"

[server]
host = "127.0.0.1"
port = 8000
```

## Storage Structure

```
~/.reimage/
├── config.toml               # User configuration
├── palettes/                 # Saved brand palettes
│   └── claude-code-dark.json
├── models/                   # Downloaded AI models
│   └── u2net.onnx
└── projects/
    └── claude-code-logos/
        ├── project.json      # Metadata, palette links
        ├── originals/        # Untouched uploads
        ├── processed/        # Current versions
        └── history/          # Edit history snapshots
```

**Storage Behaviors**:
- First run auto-downloads required models (~170MB for u2net)
- Projects are self-contained (can be zipped/moved)
- History auto-prunes after 30 days (configurable)

## Dependencies

**Python packages**:
- pillow, pillow-heif (image processing)
- rembg (background removal)
- vtracer (vectorization)
- fastapi, uvicorn (web API)
- typer (CLI)
- cairosvg, pdf2image, img2pdf, rawpy (format support)

**Frontend**:
- React
- Standard build tooling (Vite or similar)

## Future Considerations

These are explicitly out of scope for v1 but may be considered later:
- AI image generation integration
- Plugin system for custom processors
- Cloud sync for projects
- Team/collaboration features
