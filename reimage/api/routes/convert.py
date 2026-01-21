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
