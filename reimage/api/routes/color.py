"""Color API routes."""
import io
from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import StreamingResponse
from PIL import Image
import numpy as np

router = APIRouter(prefix="/color", tags=["color"])


def hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


@router.post("/replace")
async def replace_color(
    file: UploadFile = File(...),
    from_color: str = Form(...),
    to_color: str = Form(...),
    tolerance: int = Form(0),
):
    """Replace a color in an image.

    Args:
        file: Image file
        from_color: Color to replace (hex, e.g., #FF0000)
        to_color: Replacement color (hex)
        tolerance: Color matching tolerance (0-255)
    """
    content = await file.read()
    img = Image.open(io.BytesIO(content))

    # Convert to numpy array for processing
    data = np.array(img)

    from_rgb = hex_to_rgb(from_color)
    to_rgb = hex_to_rgb(to_color)

    # Handle different image modes
    if img.mode == "RGBA":
        r, g, b, a = data[:, :, 0], data[:, :, 1], data[:, :, 2], data[:, :, 3]
    else:
        if img.mode != "RGB":
            img = img.convert("RGB")
            data = np.array(img)
        r, g, b = data[:, :, 0], data[:, :, 1], data[:, :, 2]
        a = None

    # Create mask for pixels matching from_color within tolerance
    mask = (
        (np.abs(r.astype(int) - from_rgb[0]) <= tolerance) &
        (np.abs(g.astype(int) - from_rgb[1]) <= tolerance) &
        (np.abs(b.astype(int) - from_rgb[2]) <= tolerance)
    )

    # Apply replacement
    data[mask] = to_rgb if a is None else (*to_rgb, data[mask][:, 3])

    result = Image.fromarray(data, mode=img.mode)

    output = io.BytesIO()
    result.save(output, format="PNG")
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="image/png",
        headers={"Content-Disposition": "attachment; filename=color_replaced.png"},
    )


@router.post("/grayscale")
async def to_grayscale(
    file: UploadFile = File(...),
):
    """Convert image to grayscale.

    Args:
        file: Image file
    """
    content = await file.read()
    img = Image.open(io.BytesIO(content))

    # Preserve alpha channel if present
    if img.mode == "RGBA":
        r, g, b, a = img.split()
        gray = img.convert("L")
        result = Image.merge("LA", (gray, a)).convert("RGBA")
    else:
        result = img.convert("L")

    output = io.BytesIO()
    result.save(output, format="PNG")
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="image/png",
        headers={"Content-Disposition": "attachment; filename=grayscale.png"},
    )


@router.post("/hue")
async def shift_hue(
    file: UploadFile = File(...),
    degrees: float = Form(...),
):
    """Shift the hue of an image.

    Args:
        file: Image file
        degrees: Hue shift in degrees (0-360)
    """
    content = await file.read()
    img = Image.open(io.BytesIO(content))

    # Convert to HSV for hue manipulation
    if img.mode == "RGBA":
        rgb_img = img.convert("RGB")
        alpha = img.getchannel("A")
    else:
        rgb_img = img.convert("RGB")
        alpha = None

    hsv_img = rgb_img.convert("HSV")
    data = np.array(hsv_img)

    # Shift hue (H channel is 0-255, representing 0-360 degrees)
    shift = int((degrees / 360.0) * 255) % 255
    data[:, :, 0] = (data[:, :, 0].astype(int) + shift) % 256

    result = Image.fromarray(data, mode="HSV").convert("RGB")

    if alpha:
        result = Image.merge("RGBA", (*result.split(), alpha))

    output = io.BytesIO()
    result.save(output, format="PNG")
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="image/png",
        headers={"Content-Disposition": "attachment; filename=hue_shifted.png"},
    )
