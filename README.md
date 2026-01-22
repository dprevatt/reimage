# ReImage

Image processing tool for logo creation and refinement. Provides both a CLI and REST API for image manipulation tasks including format conversion, background removal, color operations, and vectorization.

## Features

- **Format Conversion**: Convert between PNG, JPEG, WebP, and other formats with quality control
- **Background Removal**: AI-powered background removal using rembg with multiple model options
- **Color Operations**: Replace colors, convert to grayscale, shift hue
- **Vectorization**: Convert raster images to SVG vector format
- **Project Management**: Organize images into projects with history tracking

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/reimage.git
cd reimage

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install with all dependencies
pip install -e ".[all]"
```

### Optional Dependencies

```bash
# CLI only
pip install -e ".[cli]"

# Web API only
pip install -e ".[web]"

# Development
pip install -e ".[dev]"
```

## CLI Usage

### Format Conversion

```bash
# Convert PNG to JPEG
reimage convert input.png output.jpg

# Convert with quality setting
reimage convert input.png output.jpg --quality 85
```

### Background Removal

```bash
# Remove background (default model: u2net)
reimage bg remove input.png output.png

# Use a specific model
reimage bg remove input.png output.png --model u2netp

# Show confidence score
reimage bg remove input.png output.png --confidence
```

### Color Operations

```bash
# Replace a color
reimage color replace input.png output.png --from "#FF0000" --to "#00FF00"

# Replace with tolerance
reimage color replace input.png output.png --from "#FF0000" --to "#00FF00" --tolerance 30

# Convert to grayscale
reimage color grayscale input.png output.png

# Shift hue
reimage color hue input.png output.png --degrees 120
```

### Vectorization

```bash
# Convert to SVG
reimage vectorize input.png output.svg

# Control color precision
reimage vectorize input.png output.svg --colors 4
```

### Project Management

```bash
# Create a new project
reimage project create my-logo

# List projects
reimage project list
```

## API Usage

Start the API server:

```bash
uvicorn reimage.api.main:app --reload
```

The API will be available at `http://localhost:8000`. Interactive documentation is at `http://localhost:8000/docs`.

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/version` | GET | API version |
| `/convert` | POST | Convert image format |
| `/bg/remove` | POST | Remove background |
| `/color/replace` | POST | Replace color |
| `/color/grayscale` | POST | Convert to grayscale |
| `/color/hue` | POST | Shift hue |
| `/vectorize` | POST | Convert to SVG |
| `/projects` | GET | List projects |
| `/projects` | POST | Create project |
| `/projects/{name}` | GET | Get project details |
| `/projects/{name}/images` | POST | Upload image to project |

### API Examples

```python
import httpx

# Convert image
with open("input.png", "rb") as f:
    response = httpx.post(
        "http://localhost:8000/convert",
        files={"file": ("input.png", f, "image/png")},
        data={"format": "jpeg", "quality": 85},
    )
    with open("output.jpg", "wb") as out:
        out.write(response.content)

# Remove background
with open("input.png", "rb") as f:
    response = httpx.post(
        "http://localhost:8000/bg/remove",
        files={"file": ("input.png", f, "image/png")},
    )
    with open("no_bg.png", "wb") as out:
        out.write(response.content)
```

## Python API

```python
from reimage.core.convert import convert_image
from reimage.core.background import remove_background
from reimage.core.color import replace_color, to_grayscale, shift_hue
from reimage.core.vectorize import vectorize_image
from reimage.storage.project import Project

# Convert image
convert_image("input.png", "output.jpg", quality=85)

# Remove background
remove_background("input.png", "no_bg.png")

# With confidence score
path, confidence = remove_background("input.png", "no_bg.png", return_confidence=True)
print(f"Confidence: {confidence:.1%}")

# Replace color
replace_color("input.png", "output.png", from_color="#FF0000", to_color="#00FF00")

# Convert to grayscale
to_grayscale("input.png", "grayscale.png")

# Shift hue
shift_hue("input.png", "shifted.png", degrees=120)

# Vectorize
vectorize_image("input.png", "output.svg")

# Project management
project = Project.create("my-logo")
project.add_image("logo.png")
images = project.list_images()
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=reimage

# Run specific test file
pytest tests/core/test_convert.py -v
```

## License

MIT License
