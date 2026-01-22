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
