# ReImage Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build an image processing tool with CLI and web dashboard for creating/refining logos.

**Architecture:** Python package with shared processing core used by both Typer CLI and FastAPI web server. React frontend for dashboard. Local-first storage with JSON metadata and file-based history.

**Tech Stack:** Python 3.11+, Pillow, rembg, vtracer, Typer, FastAPI, React

---

## Phase 1: Project Foundation

### Task 1: Initialize Python Package

**Files:**
- Create: `pyproject.toml`
- Create: `reimage/__init__.py`
- Create: `reimage/core/__init__.py`
- Create: `tests/__init__.py`
- Create: `tests/core/__init__.py`

**Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "reimage"
version = "0.1.0"
description = "Image processing tool for logo creation and refinement"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "pillow>=10.0.0",
    "pillow-heif>=0.13.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
]
cli = [
    "typer>=0.9.0",
]
web = [
    "fastapi>=0.100.0",
    "uvicorn>=0.23.0",
]
all = [
    "reimage[dev,cli,web]",
    "rembg>=2.0.50",
    "onnxruntime>=1.16.0",
]

[project.scripts]
reimage = "reimage.cli:app"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
```

**Step 2: Create package structure**

```bash
mkdir -p reimage/core tests/core
touch reimage/__init__.py
touch reimage/core/__init__.py
touch tests/__init__.py
touch tests/core/__init__.py
```

**Step 3: Add version to __init__.py**

`reimage/__init__.py`:
```python
__version__ = "0.1.0"
```

**Step 4: Create virtual environment and install**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**Step 5: Verify installation**

Run: `python -c "import reimage; print(reimage.__version__)"`
Expected: `0.1.0`

**Step 6: Commit**

```bash
git add pyproject.toml reimage/ tests/
git commit -m "feat: initialize Python package structure"
```

---

### Task 2: Format Conversion - Basic Test Setup

**Files:**
- Create: `reimage/core/convert.py`
- Create: `tests/core/test_convert.py`
- Create: `tests/fixtures/` (directory for test images)

**Step 1: Create a test fixture image**

```bash
mkdir -p tests/fixtures
python -c "
from PIL import Image
img = Image.new('RGB', (100, 100), color='red')
img.save('tests/fixtures/test_red.png')
"
```

**Step 2: Write the failing test**

`tests/core/test_convert.py`:
```python
from pathlib import Path
import pytest
from PIL import Image

from reimage.core.convert import convert_image


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


@pytest.fixture
def tmp_output(tmp_path):
    return tmp_path / "output.jpg"


def test_convert_png_to_jpg(test_image_path, tmp_output):
    """Convert PNG to JPG format."""
    result = convert_image(test_image_path, tmp_output)

    assert result.exists()
    assert result.suffix == ".jpg"

    img = Image.open(result)
    assert img.format == "JPEG"
```

**Step 3: Run test to verify it fails**

Run: `pytest tests/core/test_convert.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'reimage.core.convert'"

**Step 4: Write minimal implementation**

`reimage/core/convert.py`:
```python
"""Image format conversion."""
from pathlib import Path

from PIL import Image


def convert_image(input_path: Path, output_path: Path) -> Path:
    """Convert an image to a different format.

    Format is determined by output_path extension.

    Args:
        input_path: Source image path
        output_path: Destination path (extension determines format)

    Returns:
        Path to the converted image
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    img = Image.open(input_path)

    # Convert RGBA to RGB for formats that don't support alpha
    if img.mode == "RGBA" and output_path.suffix.lower() in (".jpg", ".jpeg"):
        img = img.convert("RGB")

    img.save(output_path)
    return output_path
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/core/test_convert.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add reimage/core/convert.py tests/core/test_convert.py tests/fixtures/
git commit -m "feat: add basic image format conversion"
```

---

### Task 3: Format Conversion - Quality Options

**Files:**
- Modify: `reimage/core/convert.py`
- Modify: `tests/core/test_convert.py`

**Step 1: Write the failing test**

Add to `tests/core/test_convert.py`:
```python
def test_convert_with_quality(test_image_path, tmp_path):
    """Convert with custom quality setting."""
    output_high = tmp_path / "high.jpg"
    output_low = tmp_path / "low.jpg"

    convert_image(test_image_path, output_high, quality=95)
    convert_image(test_image_path, output_low, quality=10)

    # Higher quality should produce larger file
    assert output_high.stat().st_size > output_low.stat().st_size
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_convert.py::test_convert_with_quality -v`
Expected: FAIL with "TypeError: convert_image() got an unexpected keyword argument 'quality'"

**Step 3: Update implementation**

`reimage/core/convert.py`:
```python
"""Image format conversion."""
from pathlib import Path
from typing import Optional

from PIL import Image


def convert_image(
    input_path: Path,
    output_path: Path,
    quality: Optional[int] = None,
) -> Path:
    """Convert an image to a different format.

    Format is determined by output_path extension.

    Args:
        input_path: Source image path
        output_path: Destination path (extension determines format)
        quality: Quality for lossy formats (1-100), None for default

    Returns:
        Path to the converted image
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    img = Image.open(input_path)

    # Convert RGBA to RGB for formats that don't support alpha
    if img.mode == "RGBA" and output_path.suffix.lower() in (".jpg", ".jpeg"):
        img = img.convert("RGB")

    save_kwargs = {}
    if quality is not None:
        save_kwargs["quality"] = quality

    img.save(output_path, **save_kwargs)
    return output_path
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/core/test_convert.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add reimage/core/convert.py tests/core/test_convert.py
git commit -m "feat: add quality option to format conversion"
```

---

### Task 4: Format Conversion - WebP Support

**Files:**
- Modify: `tests/core/test_convert.py`

**Step 1: Write the failing test**

Add to `tests/core/test_convert.py`:
```python
def test_convert_to_webp(test_image_path, tmp_path):
    """Convert PNG to WebP format."""
    output = tmp_path / "output.webp"

    result = convert_image(test_image_path, output)

    assert result.exists()
    img = Image.open(result)
    assert img.format == "WEBP"


def test_convert_webp_with_quality(test_image_path, tmp_path):
    """WebP conversion respects quality setting."""
    output_high = tmp_path / "high.webp"
    output_low = tmp_path / "low.webp"

    convert_image(test_image_path, output_high, quality=95)
    convert_image(test_image_path, output_low, quality=10)

    assert output_high.stat().st_size > output_low.stat().st_size
```

**Step 2: Run tests to verify they pass**

Run: `pytest tests/core/test_convert.py -v`
Expected: All tests PASS (Pillow handles WebP natively)

**Step 3: Commit**

```bash
git add tests/core/test_convert.py
git commit -m "test: verify WebP format conversion"
```

---

### Task 5: Format Conversion - PNG with Transparency

**Files:**
- Modify: `tests/core/test_convert.py`

**Step 1: Create test fixture with transparency**

```bash
python -c "
from PIL import Image
img = Image.new('RGBA', (100, 100), color=(255, 0, 0, 128))
img.save('tests/fixtures/test_transparent.png')
"
```

**Step 2: Write the failing test**

Add to `tests/core/test_convert.py`:
```python
@pytest.fixture
def transparent_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_transparent.png"


def test_preserve_transparency_in_png(transparent_image_path, tmp_path):
    """PNG to PNG preserves transparency."""
    output = tmp_path / "output.png"

    result = convert_image(transparent_image_path, output)

    img = Image.open(result)
    assert img.mode == "RGBA"


def test_transparency_to_jpg_converts_to_rgb(transparent_image_path, tmp_path):
    """RGBA to JPG converts to RGB (no transparency)."""
    output = tmp_path / "output.jpg"

    result = convert_image(transparent_image_path, output)

    img = Image.open(result)
    assert img.mode == "RGB"
```

**Step 3: Run tests to verify they pass**

Run: `pytest tests/core/test_convert.py -v`
Expected: All tests PASS

**Step 4: Commit**

```bash
git add tests/fixtures/test_transparent.png tests/core/test_convert.py
git commit -m "test: verify transparency handling in conversion"
```

---

## Phase 2: Background Removal

### Task 6: Background Removal - Basic Implementation

**Files:**
- Create: `reimage/core/background.py`
- Create: `tests/core/test_background.py`

**Step 1: Update dependencies**

Add rembg to installed dependencies:
```bash
pip install rembg onnxruntime
```

**Step 2: Write the failing test**

`tests/core/test_background.py`:
```python
from pathlib import Path
import pytest
from PIL import Image

from reimage.core.background import remove_background


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


def test_remove_background_returns_rgba(test_image_path, tmp_path):
    """Background removal returns image with alpha channel."""
    output = tmp_path / "output.png"

    result = remove_background(test_image_path, output)

    assert result.exists()
    img = Image.open(result)
    assert img.mode == "RGBA"


def test_remove_background_returns_confidence(test_image_path, tmp_path):
    """Background removal returns confidence score."""
    output = tmp_path / "output.png"

    result, confidence = remove_background(test_image_path, output, return_confidence=True)

    assert result.exists()
    assert 0.0 <= confidence <= 1.0
```

**Step 3: Run test to verify it fails**

Run: `pytest tests/core/test_background.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'reimage.core.background'"

**Step 4: Write minimal implementation**

`reimage/core/background.py`:
```python
"""Background removal using rembg."""
from pathlib import Path
from typing import Optional, Tuple, Union

from PIL import Image
from rembg import remove


def remove_background(
    input_path: Path,
    output_path: Path,
    return_confidence: bool = False,
) -> Union[Path, Tuple[Path, float]]:
    """Remove background from an image.

    Args:
        input_path: Source image path
        output_path: Destination path for result
        return_confidence: If True, also return confidence score

    Returns:
        Path to output image, or tuple of (path, confidence) if return_confidence=True
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    img = Image.open(input_path)
    result = remove(img)

    result.save(output_path)

    if return_confidence:
        # Estimate confidence based on alpha channel variance
        # Higher variance = cleaner separation = higher confidence
        alpha = result.getchannel("A")
        histogram = alpha.histogram()

        # Count pixels that are clearly foreground (>200) or background (<55)
        clear_pixels = sum(histogram[:55]) + sum(histogram[200:])
        total_pixels = sum(histogram)
        confidence = clear_pixels / total_pixels if total_pixels > 0 else 0.0

        return output_path, confidence

    return output_path
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/core/test_background.py -v`
Expected: All tests PASS (first run may download model ~170MB)

**Step 6: Commit**

```bash
git add reimage/core/background.py tests/core/test_background.py
git commit -m "feat: add background removal with rembg"
```

---

### Task 7: Background Removal - Model Selection

**Files:**
- Modify: `reimage/core/background.py`
- Modify: `tests/core/test_background.py`

**Step 1: Write the failing test**

Add to `tests/core/test_background.py`:
```python
def test_remove_background_with_model(test_image_path, tmp_path):
    """Can specify which model to use."""
    output = tmp_path / "output.png"

    # u2net is the default, should work
    result = remove_background(test_image_path, output, model="u2net")

    assert result.exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_background.py::test_remove_background_with_model -v`
Expected: FAIL with "TypeError: remove_background() got an unexpected keyword argument 'model'"

**Step 3: Update implementation**

Update `reimage/core/background.py`:
```python
"""Background removal using rembg."""
from pathlib import Path
from typing import Optional, Tuple, Union

from PIL import Image
from rembg import remove, new_session


SUPPORTED_MODELS = [
    "u2net",
    "u2netp",
    "u2net_human_seg",
    "isnet-general-use",
]


def remove_background(
    input_path: Path,
    output_path: Path,
    model: str = "u2net",
    return_confidence: bool = False,
) -> Union[Path, Tuple[Path, float]]:
    """Remove background from an image.

    Args:
        input_path: Source image path
        output_path: Destination path for result
        model: Model to use (u2net, u2netp, u2net_human_seg, isnet-general-use)
        return_confidence: If True, also return confidence score

    Returns:
        Path to output image, or tuple of (path, confidence) if return_confidence=True
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    if model not in SUPPORTED_MODELS:
        raise ValueError(f"Unsupported model: {model}. Use one of: {SUPPORTED_MODELS}")

    img = Image.open(input_path)
    session = new_session(model)
    result = remove(img, session=session)

    result.save(output_path)

    if return_confidence:
        alpha = result.getchannel("A")
        histogram = alpha.histogram()
        clear_pixels = sum(histogram[:55]) + sum(histogram[200:])
        total_pixels = sum(histogram)
        confidence = clear_pixels / total_pixels if total_pixels > 0 else 0.0

        return output_path, confidence

    return output_path
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/core/test_background.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add reimage/core/background.py tests/core/test_background.py
git commit -m "feat: add model selection for background removal"
```

---

## Phase 3: Color Manipulation

### Task 8: Color Replace - Basic Implementation

**Files:**
- Create: `reimage/core/color.py`
- Create: `tests/core/test_color.py`

**Step 1: Write the failing test**

`tests/core/test_color.py`:
```python
from pathlib import Path
import pytest
from PIL import Image

from reimage.core.color import replace_color


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


def test_replace_color_exact(test_image_path, tmp_path):
    """Replace exact color in image."""
    output = tmp_path / "output.png"

    # Replace red with blue
    result = replace_color(
        test_image_path,
        output,
        from_color="#FF0000",
        to_color="#0000FF",
    )

    assert result.exists()
    img = Image.open(result)
    # Check that a pixel is now blue
    pixel = img.getpixel((50, 50))
    assert pixel[0] == 0  # R
    assert pixel[2] == 255  # B
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_color.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'reimage.core.color'"

**Step 3: Write minimal implementation**

`reimage/core/color.py`:
```python
"""Color manipulation utilities."""
from pathlib import Path
from typing import Tuple

from PIL import Image
import numpy as np


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def replace_color(
    input_path: Path,
    output_path: Path,
    from_color: str,
    to_color: str,
    tolerance: int = 0,
) -> Path:
    """Replace a color in an image with another color.

    Args:
        input_path: Source image path
        output_path: Destination path
        from_color: Color to replace (hex format, e.g., "#FF0000")
        to_color: Replacement color (hex format)
        tolerance: Color matching tolerance (0-255)

    Returns:
        Path to output image
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    img = Image.open(input_path).convert("RGBA")
    data = np.array(img)

    from_rgb = hex_to_rgb(from_color)
    to_rgb = hex_to_rgb(to_color)

    # Create mask for pixels matching from_color within tolerance
    if tolerance == 0:
        mask = (
            (data[:, :, 0] == from_rgb[0]) &
            (data[:, :, 1] == from_rgb[1]) &
            (data[:, :, 2] == from_rgb[2])
        )
    else:
        mask = (
            (np.abs(data[:, :, 0].astype(int) - from_rgb[0]) <= tolerance) &
            (np.abs(data[:, :, 1].astype(int) - from_rgb[1]) <= tolerance) &
            (np.abs(data[:, :, 2].astype(int) - from_rgb[2]) <= tolerance)
        )

    # Replace colors
    data[mask, 0] = to_rgb[0]
    data[mask, 1] = to_rgb[1]
    data[mask, 2] = to_rgb[2]

    result = Image.fromarray(data)
    result.save(output_path)

    return output_path
```

**Step 4: Update pyproject.toml to include numpy**

Add `numpy>=1.24.0` to the dependencies list in pyproject.toml:
```bash
pip install numpy
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/core/test_color.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/core/color.py tests/core/test_color.py pyproject.toml
git commit -m "feat: add color replacement"
```

---

### Task 9: Color Replace - Tolerance

**Files:**
- Modify: `tests/core/test_color.py`

**Step 1: Create gradient test fixture**

```bash
python -c "
from PIL import Image
import numpy as np

# Create image with red gradient
data = np.zeros((100, 100, 3), dtype=np.uint8)
for x in range(100):
    shade = 200 + int(x * 0.55)  # 200-255 red values
    data[:, x] = [min(shade, 255), 0, 0]

img = Image.fromarray(data, 'RGB')
img.save('tests/fixtures/test_red_gradient.png')
"
```

**Step 2: Write the failing test**

Add to `tests/core/test_color.py`:
```python
@pytest.fixture
def gradient_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red_gradient.png"


def test_replace_color_with_tolerance(gradient_image_path, tmp_path):
    """Replace colors within tolerance range."""
    output = tmp_path / "output.png"

    # Replace red shades (tolerance of 30) with blue
    result = replace_color(
        gradient_image_path,
        output,
        from_color="#FF0000",
        to_color="#0000FF",
        tolerance=30,
    )

    img = Image.open(result)
    # Right side of gradient (255 red) should be blue now
    pixel = img.getpixel((99, 50))
    assert pixel[2] == 255  # B should be 255
```

**Step 3: Run test to verify it passes**

Run: `pytest tests/core/test_color.py -v`
Expected: All tests PASS

**Step 4: Commit**

```bash
git add tests/fixtures/test_red_gradient.png tests/core/test_color.py
git commit -m "test: verify color replacement with tolerance"
```

---

### Task 10: Grayscale Conversion

**Files:**
- Modify: `reimage/core/color.py`
- Modify: `tests/core/test_color.py`

**Step 1: Write the failing test**

Add to `tests/core/test_color.py`:
```python
from reimage.core.color import replace_color, to_grayscale


def test_to_grayscale(test_image_path, tmp_path):
    """Convert image to grayscale."""
    output = tmp_path / "output.png"

    result = to_grayscale(test_image_path, output)

    assert result.exists()
    img = Image.open(result)
    # Check that R, G, B are equal (grayscale)
    pixel = img.getpixel((50, 50))
    assert pixel[0] == pixel[1] == pixel[2]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_color.py::test_to_grayscale -v`
Expected: FAIL with "ImportError: cannot import name 'to_grayscale'"

**Step 3: Add implementation**

Add to `reimage/core/color.py`:
```python
def to_grayscale(input_path: Path, output_path: Path) -> Path:
    """Convert image to grayscale.

    Args:
        input_path: Source image path
        output_path: Destination path

    Returns:
        Path to output image
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    img = Image.open(input_path)

    # Convert to grayscale then back to RGB/RGBA to preserve format
    gray = img.convert("L")

    if img.mode == "RGBA":
        # Preserve alpha channel
        alpha = img.getchannel("A")
        result = Image.merge("RGBA", (gray, gray, gray, alpha))
    else:
        result = Image.merge("RGB", (gray, gray, gray))

    result.save(output_path)
    return output_path
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/core/test_color.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add reimage/core/color.py tests/core/test_color.py
git commit -m "feat: add grayscale conversion"
```

---

### Task 11: Hue Shift

**Files:**
- Modify: `reimage/core/color.py`
- Modify: `tests/core/test_color.py`

**Step 1: Write the failing test**

Add to `tests/core/test_color.py`:
```python
from reimage.core.color import replace_color, to_grayscale, shift_hue


def test_shift_hue(test_image_path, tmp_path):
    """Shift hue of image."""
    output = tmp_path / "output.png"

    # Shift hue by 120 degrees (red -> green)
    result = shift_hue(test_image_path, output, degrees=120)

    assert result.exists()
    img = Image.open(result)
    pixel = img.getpixel((50, 50))
    # Red shifted by 120 degrees should be greenish
    assert pixel[1] > pixel[0]  # G > R
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_color.py::test_shift_hue -v`
Expected: FAIL with "ImportError: cannot import name 'shift_hue'"

**Step 3: Add implementation**

Add to `reimage/core/color.py`:
```python
def shift_hue(input_path: Path, output_path: Path, degrees: float) -> Path:
    """Shift the hue of all colors in an image.

    Args:
        input_path: Source image path
        output_path: Destination path
        degrees: Hue shift in degrees (0-360)

    Returns:
        Path to output image
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    img = Image.open(input_path)

    # Preserve alpha if present
    alpha = None
    if img.mode == "RGBA":
        alpha = img.getchannel("A")
        img = img.convert("RGB")

    # Convert to HSV, shift hue, convert back
    hsv = img.convert("HSV")
    h, s, v = hsv.split()

    # Shift hue (0-255 maps to 0-360 degrees)
    shift = int((degrees / 360.0) * 255)
    h_data = np.array(h)
    h_data = (h_data.astype(int) + shift) % 256
    h = Image.fromarray(h_data.astype(np.uint8))

    result = Image.merge("HSV", (h, s, v)).convert("RGB")

    if alpha is not None:
        result = Image.merge("RGBA", (*result.split(), alpha))

    result.save(output_path)
    return output_path
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/core/test_color.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add reimage/core/color.py tests/core/test_color.py
git commit -m "feat: add hue shift"
```

---

## Phase 4: CLI Foundation

### Task 12: CLI App Structure

**Files:**
- Create: `reimage/cli/__init__.py`
- Create: `reimage/cli/main.py`
- Create: `tests/cli/__init__.py`
- Create: `tests/cli/test_cli.py`

**Step 1: Install CLI dependencies**

```bash
pip install typer
```

**Step 2: Write the failing test**

`tests/cli/test_cli.py`:
```python
from typer.testing import CliRunner

from reimage.cli.main import app


runner = CliRunner()


def test_cli_version():
    """CLI shows version."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout
```

**Step 3: Run test to verify it fails**

Run: `pytest tests/cli/test_cli.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 4: Create CLI structure**

`reimage/cli/__init__.py`:
```python
from reimage.cli.main import app

__all__ = ["app"]
```

`reimage/cli/main.py`:
```python
"""ReImage CLI."""
import typer

from reimage import __version__

app = typer.Typer(
    name="reimage",
    help="Image processing tool for logo creation and refinement.",
    no_args_is_help=True,
)


def version_callback(value: bool):
    if value:
        print(f"reimage {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
):
    """ReImage - Image processing for logo creation."""
    pass
```

**Step 5: Create tests directory**

```bash
mkdir -p tests/cli
touch tests/cli/__init__.py
```

**Step 6: Run test to verify it passes**

Run: `pytest tests/cli/test_cli.py -v`
Expected: All tests PASS

**Step 7: Commit**

```bash
git add reimage/cli/ tests/cli/
git commit -m "feat: add CLI app structure with version command"
```

---

### Task 13: CLI Convert Command

**Files:**
- Create: `reimage/cli/commands/convert.py`
- Create: `reimage/cli/commands/__init__.py`
- Modify: `reimage/cli/main.py`
- Modify: `tests/cli/test_cli.py`

**Step 1: Write the failing test**

Add to `tests/cli/test_cli.py`:
```python
from pathlib import Path
import pytest


@pytest.fixture
def test_image(tmp_path):
    """Create a test image."""
    from PIL import Image
    img = Image.new("RGB", (100, 100), color="red")
    path = tmp_path / "input.png"
    img.save(path)
    return path


def test_cli_convert(test_image, tmp_path):
    """CLI converts image format."""
    output = tmp_path / "output.jpg"

    result = runner.invoke(app, [
        "convert",
        str(test_image),
        str(output),
    ])

    assert result.exit_code == 0
    assert output.exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/cli/test_cli.py::test_cli_convert -v`
Expected: FAIL with "No such command 'convert'"

**Step 3: Create convert command**

`reimage/cli/commands/__init__.py`:
```python
"""CLI commands."""
```

`reimage/cli/commands/convert.py`:
```python
"""Convert command."""
from pathlib import Path
from typing import Optional

import typer

from reimage.core.convert import convert_image

app = typer.Typer(help="Convert images between formats.")


@app.command()
def convert(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    quality: Optional[int] = typer.Option(
        None, "--quality", "-q",
        help="Quality for lossy formats (1-100)",
    ),
):
    """Convert an image to a different format."""
    try:
        result = convert_image(input_path, output_path, quality=quality)
        typer.echo(f"Converted: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
```

**Step 4: Update main.py to include convert command**

Update `reimage/cli/main.py`:
```python
"""ReImage CLI."""
import typer

from reimage import __version__
from reimage.cli.commands import convert

app = typer.Typer(
    name="reimage",
    help="Image processing tool for logo creation and refinement.",
    no_args_is_help=True,
)

# Register commands
app.command()(convert.convert)


def version_callback(value: bool):
    if value:
        print(f"reimage {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
):
    """ReImage - Image processing for logo creation."""
    pass
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/cli/test_cli.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/cli/ tests/cli/
git commit -m "feat: add CLI convert command"
```

---

### Task 14: CLI Background Remove Command

**Files:**
- Create: `reimage/cli/commands/bg.py`
- Modify: `reimage/cli/main.py`
- Modify: `tests/cli/test_cli.py`

**Step 1: Write the failing test**

Add to `tests/cli/test_cli.py`:
```python
def test_cli_bg_remove(test_image, tmp_path):
    """CLI removes background."""
    output = tmp_path / "output.png"

    result = runner.invoke(app, [
        "bg", "remove",
        str(test_image),
        str(output),
    ])

    assert result.exit_code == 0
    assert output.exists()

    from PIL import Image
    img = Image.open(output)
    assert img.mode == "RGBA"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/cli/test_cli.py::test_cli_bg_remove -v`
Expected: FAIL with "No such command 'bg'"

**Step 3: Create bg command group**

`reimage/cli/commands/bg.py`:
```python
"""Background commands."""
from pathlib import Path
from typing import Optional

import typer

from reimage.core.background import remove_background, SUPPORTED_MODELS

app = typer.Typer(help="Background operations.")


@app.command()
def remove(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    model: str = typer.Option(
        "u2net", "--model", "-m",
        help=f"Model to use: {', '.join(SUPPORTED_MODELS)}",
    ),
    show_confidence: bool = typer.Option(
        False, "--confidence", "-c",
        help="Show confidence score",
    ),
):
    """Remove background from an image."""
    try:
        if show_confidence:
            result, confidence = remove_background(
                input_path, output_path, model=model, return_confidence=True
            )
            typer.echo(f"Removed background: {result}")
            typer.echo(f"Confidence: {confidence:.1%}")
        else:
            result = remove_background(input_path, output_path, model=model)
            typer.echo(f"Removed background: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
```

**Step 4: Update main.py**

Update `reimage/cli/main.py`:
```python
"""ReImage CLI."""
import typer

from reimage import __version__
from reimage.cli.commands import convert, bg

app = typer.Typer(
    name="reimage",
    help="Image processing tool for logo creation and refinement.",
    no_args_is_help=True,
)

# Register commands
app.command()(convert.convert)
app.add_typer(bg.app, name="bg")


def version_callback(value: bool):
    if value:
        print(f"reimage {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
):
    """ReImage - Image processing for logo creation."""
    pass
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/cli/test_cli.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/cli/ tests/cli/
git commit -m "feat: add CLI bg remove command"
```

---

### Task 15: CLI Color Commands

**Files:**
- Create: `reimage/cli/commands/color.py`
- Modify: `reimage/cli/main.py`
- Modify: `tests/cli/test_cli.py`

**Step 1: Write the failing test**

Add to `tests/cli/test_cli.py`:
```python
def test_cli_color_replace(test_image, tmp_path):
    """CLI replaces color."""
    output = tmp_path / "output.png"

    result = runner.invoke(app, [
        "color", "replace",
        str(test_image),
        str(output),
        "--from", "#FF0000",
        "--to", "#0000FF",
    ])

    assert result.exit_code == 0
    assert output.exists()


def test_cli_color_grayscale(test_image, tmp_path):
    """CLI converts to grayscale."""
    output = tmp_path / "output.png"

    result = runner.invoke(app, [
        "color", "grayscale",
        str(test_image),
        str(output),
    ])

    assert result.exit_code == 0
    assert output.exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/cli/test_cli.py::test_cli_color_replace -v`
Expected: FAIL with "No such command 'color'"

**Step 3: Create color command group**

`reimage/cli/commands/color.py`:
```python
"""Color commands."""
from pathlib import Path
from typing import Optional

import typer

from reimage.core.color import replace_color, to_grayscale, shift_hue

app = typer.Typer(help="Color operations.")


@app.command()
def replace(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    from_color: str = typer.Option(
        ..., "--from", "-f",
        help="Color to replace (hex, e.g., #FF0000)",
    ),
    to_color: str = typer.Option(
        ..., "--to", "-t",
        help="Replacement color (hex)",
    ),
    tolerance: int = typer.Option(
        0, "--tolerance",
        help="Color matching tolerance (0-255)",
    ),
):
    """Replace a color in an image."""
    try:
        result = replace_color(
            input_path, output_path,
            from_color=from_color, to_color=to_color,
            tolerance=tolerance,
        )
        typer.echo(f"Replaced color: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def grayscale(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
):
    """Convert image to grayscale."""
    try:
        result = to_grayscale(input_path, output_path)
        typer.echo(f"Converted to grayscale: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def hue(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output image path"),
    degrees: float = typer.Option(
        ..., "--degrees", "-d",
        help="Hue shift in degrees (0-360)",
    ),
):
    """Shift the hue of an image."""
    try:
        result = shift_hue(input_path, output_path, degrees=degrees)
        typer.echo(f"Shifted hue: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
```

**Step 4: Update main.py**

Update imports in `reimage/cli/main.py`:
```python
from reimage.cli.commands import convert, bg, color
```

Add after bg registration:
```python
app.add_typer(color.app, name="color")
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/cli/test_cli.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/cli/ tests/cli/
git commit -m "feat: add CLI color commands"
```

---

## Phase 5: Vectorization

### Task 16: PNG to SVG Vectorization

**Files:**
- Create: `reimage/core/vectorize.py`
- Create: `tests/core/test_vectorize.py`

**Step 1: Install vtracer**

```bash
pip install vtracer
```

**Step 2: Write the failing test**

`tests/core/test_vectorize.py`:
```python
from pathlib import Path
import pytest

from reimage.core.vectorize import vectorize_image


@pytest.fixture
def test_image_path():
    return Path(__file__).parent.parent / "fixtures" / "test_red.png"


def test_vectorize_to_svg(test_image_path, tmp_path):
    """Vectorize PNG to SVG."""
    output = tmp_path / "output.svg"

    result = vectorize_image(test_image_path, output)

    assert result.exists()
    assert result.suffix == ".svg"

    content = result.read_text()
    assert "<svg" in content
    assert "</svg>" in content
```

**Step 3: Run test to verify it fails**

Run: `pytest tests/core/test_vectorize.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'reimage.core.vectorize'"

**Step 4: Write implementation**

`reimage/core/vectorize.py`:
```python
"""Image vectorization (raster to SVG)."""
from pathlib import Path
from typing import Optional

import vtracer


def vectorize_image(
    input_path: Path,
    output_path: Path,
    color_precision: int = 6,
    corner_threshold: int = 60,
    segment_length: float = 4.0,
    splice_threshold: int = 45,
    mode: str = "polygon",
) -> Path:
    """Convert a raster image to SVG vector format.

    Args:
        input_path: Source image path (PNG, JPG, etc.)
        output_path: Destination SVG path
        color_precision: Number of colors to preserve (1-8)
        corner_threshold: Corner detection threshold
        segment_length: Minimum segment length
        splice_threshold: Splice threshold for curves
        mode: Output mode ("polygon" or "spline")

    Returns:
        Path to output SVG
    """
    input_path = Path(input_path)
    output_path = Path(output_path)

    vtracer.convert_image_to_svg_py(
        str(input_path),
        str(output_path),
        colormode="color",
        hierarchical="stacked",
        mode=mode,
        filter_speckle=4,
        color_precision=color_precision,
        layer_difference=16,
        corner_threshold=corner_threshold,
        length_threshold=segment_length,
        max_iterations=10,
        splice_threshold=splice_threshold,
        path_precision=3,
    )

    return output_path
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/core/test_vectorize.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/core/vectorize.py tests/core/test_vectorize.py
git commit -m "feat: add PNG to SVG vectorization"
```

---

### Task 17: CLI Vectorize Command

**Files:**
- Modify: `reimage/cli/main.py`
- Modify: `tests/cli/test_cli.py`

**Step 1: Write the failing test**

Add to `tests/cli/test_cli.py`:
```python
def test_cli_vectorize(test_image, tmp_path):
    """CLI vectorizes image to SVG."""
    output = tmp_path / "output.svg"

    result = runner.invoke(app, [
        "vectorize",
        str(test_image),
        str(output),
    ])

    assert result.exit_code == 0
    assert output.exists()
    assert "<svg" in output.read_text()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/cli/test_cli.py::test_cli_vectorize -v`
Expected: FAIL with "No such command 'vectorize'"

**Step 3: Add vectorize command to main.py**

Add to `reimage/cli/main.py`:
```python
from reimage.core.vectorize import vectorize_image


@app.command()
def vectorize(
    input_path: Path = typer.Argument(..., help="Input image path"),
    output_path: Path = typer.Argument(..., help="Output SVG path"),
    colors: int = typer.Option(
        6, "--colors", "-c",
        help="Number of colors to preserve (1-8)",
    ),
):
    """Convert raster image to SVG vector format."""
    try:
        result = vectorize_image(input_path, output_path, color_precision=colors)
        typer.echo(f"Vectorized: {result}")
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)
```

Add Path import at top:
```python
from pathlib import Path
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/cli/test_cli.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add reimage/cli/main.py tests/cli/test_cli.py
git commit -m "feat: add CLI vectorize command"
```

---

## Phase 6: Project Storage

### Task 18: Project Model

**Files:**
- Create: `reimage/storage/__init__.py`
- Create: `reimage/storage/project.py`
- Create: `tests/storage/__init__.py`
- Create: `tests/storage/test_project.py`

**Step 1: Write the failing test**

`tests/storage/test_project.py`:
```python
from pathlib import Path
import pytest

from reimage.storage.project import Project


def test_create_project(tmp_path):
    """Create a new project."""
    projects_dir = tmp_path / "projects"

    project = Project.create("my-logo", base_path=projects_dir)

    assert project.name == "my-logo"
    assert project.path.exists()
    assert (project.path / "project.json").exists()


def test_project_add_image(tmp_path):
    """Add image to project."""
    from PIL import Image

    projects_dir = tmp_path / "projects"
    project = Project.create("my-logo", base_path=projects_dir)

    # Create test image
    img_path = tmp_path / "test.png"
    Image.new("RGB", (100, 100), "red").save(img_path)

    # Add to project
    added = project.add_image(img_path)

    assert added.exists()
    assert added.parent == project.originals_path
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/storage/test_project.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Create storage structure**

```bash
mkdir -p reimage/storage tests/storage
touch reimage/storage/__init__.py tests/storage/__init__.py
```

**Step 4: Write implementation**

`reimage/storage/project.py`:
```python
"""Project storage management."""
import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional


@dataclass
class Project:
    """A ReImage project containing images and metadata."""

    name: str
    path: Path
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    palette_id: Optional[str] = None

    @property
    def originals_path(self) -> Path:
        return self.path / "originals"

    @property
    def processed_path(self) -> Path:
        return self.path / "processed"

    @property
    def history_path(self) -> Path:
        return self.path / "history"

    @property
    def metadata_path(self) -> Path:
        return self.path / "project.json"

    @classmethod
    def create(cls, name: str, base_path: Optional[Path] = None) -> "Project":
        """Create a new project.

        Args:
            name: Project name
            base_path: Base directory for projects (default: ~/.reimage/projects)

        Returns:
            New Project instance
        """
        if base_path is None:
            base_path = Path.home() / ".reimage" / "projects"

        base_path = Path(base_path)
        project_path = base_path / name

        if project_path.exists():
            raise ValueError(f"Project already exists: {name}")

        # Create directory structure
        project_path.mkdir(parents=True)
        (project_path / "originals").mkdir()
        (project_path / "processed").mkdir()
        (project_path / "history").mkdir()

        project = cls(name=name, path=project_path)
        project._save_metadata()

        return project

    @classmethod
    def load(cls, name: str, base_path: Optional[Path] = None) -> "Project":
        """Load an existing project.

        Args:
            name: Project name
            base_path: Base directory for projects

        Returns:
            Project instance
        """
        if base_path is None:
            base_path = Path.home() / ".reimage" / "projects"

        project_path = Path(base_path) / name
        metadata_path = project_path / "project.json"

        if not metadata_path.exists():
            raise ValueError(f"Project not found: {name}")

        with open(metadata_path) as f:
            data = json.load(f)

        return cls(
            name=data["name"],
            path=project_path,
            created_at=data["created_at"],
            palette_id=data.get("palette_id"),
        )

    def add_image(self, source_path: Path) -> Path:
        """Add an image to the project.

        Args:
            source_path: Path to source image

        Returns:
            Path to image in project
        """
        source_path = Path(source_path)
        dest_path = self.originals_path / source_path.name

        # Handle duplicate names
        if dest_path.exists():
            stem = source_path.stem
            suffix = source_path.suffix
            counter = 1
            while dest_path.exists():
                dest_path = self.originals_path / f"{stem}_{counter}{suffix}"
                counter += 1

        shutil.copy2(source_path, dest_path)
        return dest_path

    def list_images(self) -> List[Path]:
        """List all original images in project."""
        return list(self.originals_path.glob("*"))

    def _save_metadata(self):
        """Save project metadata to disk."""
        data = {
            "name": self.name,
            "created_at": self.created_at,
            "palette_id": self.palette_id,
        }
        with open(self.metadata_path, "w") as f:
            json.dump(data, f, indent=2)
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/storage/test_project.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/storage/ tests/storage/
git commit -m "feat: add project storage model"
```

---

### Task 19: CLI Project Commands

**Files:**
- Create: `reimage/cli/commands/project.py`
- Modify: `reimage/cli/main.py`
- Modify: `tests/cli/test_cli.py`

**Step 1: Write the failing test**

Add to `tests/cli/test_cli.py`:
```python
def test_cli_project_create(tmp_path, monkeypatch):
    """CLI creates project."""
    # Use tmp_path as base for projects
    monkeypatch.setenv("REIMAGE_PROJECTS_DIR", str(tmp_path))

    result = runner.invoke(app, [
        "project", "create", "test-project",
        "--base-path", str(tmp_path),
    ])

    assert result.exit_code == 0
    assert (tmp_path / "test-project" / "project.json").exists()


def test_cli_project_list(tmp_path, monkeypatch):
    """CLI lists projects."""
    from reimage.storage.project import Project

    Project.create("project-1", base_path=tmp_path)
    Project.create("project-2", base_path=tmp_path)

    result = runner.invoke(app, [
        "project", "list",
        "--base-path", str(tmp_path),
    ])

    assert result.exit_code == 0
    assert "project-1" in result.stdout
    assert "project-2" in result.stdout
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/cli/test_cli.py::test_cli_project_create -v`
Expected: FAIL with "No such command 'project'"

**Step 3: Create project command group**

`reimage/cli/commands/project.py`:
```python
"""Project commands."""
from pathlib import Path
from typing import Optional

import typer

from reimage.storage.project import Project

app = typer.Typer(help="Project management.")


def get_base_path(base_path: Optional[Path]) -> Path:
    """Get projects base path."""
    if base_path:
        return base_path
    return Path.home() / ".reimage" / "projects"


@app.command()
def create(
    name: str = typer.Argument(..., help="Project name"),
    base_path: Optional[Path] = typer.Option(
        None, "--base-path",
        help="Base directory for projects",
    ),
):
    """Create a new project."""
    try:
        project = Project.create(name, base_path=get_base_path(base_path))
        typer.echo(f"Created project: {project.path}")
    except ValueError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command("list")
def list_projects(
    base_path: Optional[Path] = typer.Option(
        None, "--base-path",
        help="Base directory for projects",
    ),
):
    """List all projects."""
    base = get_base_path(base_path)

    if not base.exists():
        typer.echo("No projects found.")
        return

    projects = [d.name for d in base.iterdir() if d.is_dir()]

    if not projects:
        typer.echo("No projects found.")
        return

    for name in sorted(projects):
        typer.echo(name)
```

**Step 4: Update main.py**

Add import:
```python
from reimage.cli.commands import convert, bg, color, project
```

Add registration:
```python
app.add_typer(project.app, name="project")
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/cli/test_cli.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/cli/ tests/cli/
git commit -m "feat: add CLI project commands"
```

---

## Phase 7: Web API Foundation

### Task 20: FastAPI App Structure

**Files:**
- Create: `reimage/api/__init__.py`
- Create: `reimage/api/main.py`
- Create: `tests/api/__init__.py`
- Create: `tests/api/test_api.py`

**Step 1: Install web dependencies**

```bash
pip install fastapi uvicorn httpx
```

**Step 2: Write the failing test**

`tests/api/test_api.py`:
```python
import pytest
from fastapi.testclient import TestClient

from reimage.api.main import app


client = TestClient(app)


def test_api_health():
    """API health endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_version():
    """API returns version."""
    response = client.get("/version")

    assert response.status_code == 200
    assert "version" in response.json()
```

**Step 3: Run test to verify it fails**

Run: `pytest tests/api/test_api.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 4: Create API structure**

```bash
mkdir -p reimage/api tests/api
touch reimage/api/__init__.py tests/api/__init__.py
```

`reimage/api/main.py`:
```python
"""ReImage API."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from reimage import __version__

app = FastAPI(
    title="ReImage API",
    description="Image processing API for logo creation and refinement",
    version=__version__,
)

# CORS for web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/version")
async def version():
    """Get API version."""
    return {"version": __version__}
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/api/test_api.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/api/ tests/api/
git commit -m "feat: add FastAPI app structure"
```

---

### Task 21: API Convert Endpoint

**Files:**
- Create: `reimage/api/routes/__init__.py`
- Create: `reimage/api/routes/convert.py`
- Modify: `reimage/api/main.py`
- Modify: `tests/api/test_api.py`

**Step 1: Write the failing test**

Add to `tests/api/test_api.py`:
```python
from pathlib import Path
from PIL import Image
import io


def test_api_convert_image(tmp_path):
    """API converts uploaded image."""
    # Create test image
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/convert",
        files={"file": ("test.png", img_bytes, "image/png")},
        data={"format": "jpeg"},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_api.py::test_api_convert_image -v`
Expected: FAIL with 404 Not Found

**Step 3: Create convert route**

```bash
mkdir -p reimage/api/routes
touch reimage/api/routes/__init__.py
```

`reimage/api/routes/convert.py`:
```python
"""Convert API routes."""
import io
from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import StreamingResponse
from PIL import Image

router = APIRouter()


FORMAT_CONTENT_TYPES = {
    "jpeg": "image/jpeg",
    "jpg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
    "gif": "image/gif",
}


@router.post("/convert")
async def convert_image(
    file: UploadFile = File(...),
    format: str = Form(...),
    quality: Optional[int] = Form(None),
):
    """Convert an image to a different format.

    Args:
        file: Image file to convert
        format: Target format (jpeg, png, webp, gif)
        quality: Quality for lossy formats (1-100)
    """
    content = await file.read()
    img = Image.open(io.BytesIO(content))

    # Convert RGBA to RGB for formats that don't support alpha
    if img.mode == "RGBA" and format.lower() in ("jpeg", "jpg"):
        img = img.convert("RGB")

    output = io.BytesIO()
    save_kwargs = {"format": format.upper()}
    if quality is not None:
        save_kwargs["quality"] = quality

    # Handle format name variations
    if format.lower() == "jpg":
        save_kwargs["format"] = "JPEG"

    img.save(output, **save_kwargs)
    output.seek(0)

    content_type = FORMAT_CONTENT_TYPES.get(format.lower(), "application/octet-stream")

    return StreamingResponse(
        output,
        media_type=content_type,
        headers={"Content-Disposition": f"attachment; filename=converted.{format}"},
    )
```

**Step 4: Update main.py to include routes**

Update `reimage/api/main.py`:
```python
"""ReImage API."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from reimage import __version__
from reimage.api.routes import convert

app = FastAPI(
    title="ReImage API",
    description="Image processing API for logo creation and refinement",
    version=__version__,
)

# CORS for web frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(convert.router)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/version")
async def version():
    """Get API version."""
    return {"version": __version__}
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/api/test_api.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/api/ tests/api/
git commit -m "feat: add API convert endpoint"
```

---

### Task 22: API Background Remove Endpoint

**Files:**
- Create: `reimage/api/routes/background.py`
- Modify: `reimage/api/main.py`
- Modify: `tests/api/test_api.py`

**Step 1: Write the failing test**

Add to `tests/api/test_api.py`:
```python
def test_api_remove_background(tmp_path):
    """API removes background from image."""
    # Create test image
    img = Image.new("RGB", (100, 100), "red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)

    response = client.post(
        "/bg/remove",
        files={"file": ("test.png", img_bytes, "image/png")},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"

    # Verify result has alpha channel
    result = Image.open(io.BytesIO(response.content))
    assert result.mode == "RGBA"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_api.py::test_api_remove_background -v`
Expected: FAIL with 404 Not Found

**Step 3: Create background route**

`reimage/api/routes/background.py`:
```python
"""Background API routes."""
import io
from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import StreamingResponse
from PIL import Image
from rembg import remove, new_session

router = APIRouter(prefix="/bg", tags=["background"])


@router.post("/remove")
async def remove_background(
    file: UploadFile = File(...),
    model: str = Form("u2net"),
    return_confidence: bool = Form(False),
):
    """Remove background from an image.

    Args:
        file: Image file
        model: Model to use (u2net, u2netp, etc.)
        return_confidence: Include confidence score in response headers
    """
    content = await file.read()
    img = Image.open(io.BytesIO(content))

    session = new_session(model)
    result = remove(img, session=session)

    output = io.BytesIO()
    result.save(output, format="PNG")
    output.seek(0)

    headers = {"Content-Disposition": "attachment; filename=removed_bg.png"}

    if return_confidence:
        alpha = result.getchannel("A")
        histogram = alpha.histogram()
        clear_pixels = sum(histogram[:55]) + sum(histogram[200:])
        total_pixels = sum(histogram)
        confidence = clear_pixels / total_pixels if total_pixels > 0 else 0.0
        headers["X-Confidence"] = f"{confidence:.4f}"

    return StreamingResponse(
        output,
        media_type="image/png",
        headers=headers,
    )
```

**Step 4: Update main.py**

Add import:
```python
from reimage.api.routes import convert, background
```

Add router:
```python
app.include_router(background.router)
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/api/test_api.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add reimage/api/ tests/api/
git commit -m "feat: add API background remove endpoint"
```

---

## Remaining Tasks (Summary)

The following tasks follow the same TDD pattern:

### Task 23-25: API Color Endpoints
- POST `/color/replace` - Replace colors in image
- POST `/color/grayscale` - Convert to grayscale
- POST `/color/hue` - Shift hue

### Task 26: API Vectorize Endpoint
- POST `/vectorize` - Convert raster to SVG

### Task 27-29: API Project Endpoints
- POST `/projects` - Create project
- GET `/projects` - List projects
- GET `/projects/{name}` - Get project details
- POST `/projects/{name}/images` - Upload image to project

### Task 30-35: Web Frontend Setup
- Initialize React app with Vite
- Create dashboard layout component
- Create project sidebar component
- Create image grid component
- Create editor view component
- Connect to API

### Task 36-40: Frontend Features
- Implement file upload with drag-and-drop
- Implement batch operations UI
- Implement color picker and palette management
- Implement history timeline
- Implement export options

---

## Final Integration

### Task 41: End-to-End Test

Create integration test that:
1. Creates a project via CLI
2. Adds an image
3. Removes background
4. Changes colors
5. Vectorizes to SVG
6. Verifies all files exist

### Task 42: Documentation

- Update README.md with installation and usage
- Add CONTRIBUTING.md
- Generate API docs (FastAPI automatic)

---

## Dependencies Summary

Add to `pyproject.toml`:
```toml
dependencies = [
    "pillow>=10.0.0",
    "pillow-heif>=0.13.0",
    "numpy>=1.24.0",
    "rembg>=2.0.50",
    "onnxruntime>=1.16.0",
    "vtracer>=0.6.0",
    "typer>=0.9.0",
    "fastapi>=0.100.0",
    "uvicorn>=0.23.0",
    "python-multipart>=0.0.6",
]
```
