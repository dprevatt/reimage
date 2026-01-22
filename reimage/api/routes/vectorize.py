"""Vectorize API routes."""
import io
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import Response

import vtracer

router = APIRouter(tags=["vectorize"])


@router.post("/vectorize")
async def vectorize_image(
    file: UploadFile = File(...),
    colors: int = Form(6),
    mode: str = Form("polygon"),
):
    """Convert a raster image to SVG vector format.

    Args:
        file: Image file to vectorize
        colors: Number of colors to preserve (1-8)
        mode: Output mode ("polygon" or "spline")
    """
    content = await file.read()

    # vtracer requires file paths, so use temp files
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as input_file:
        input_file.write(content)
        input_path = Path(input_file.name)

    with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as output_file:
        output_path = Path(output_file.name)

    try:
        vtracer.convert_image_to_svg_py(
            str(input_path),
            str(output_path),
            colormode="color",
            hierarchical="stacked",
            mode=mode,
            filter_speckle=4,
            color_precision=colors,
            layer_difference=16,
            corner_threshold=60,
            length_threshold=4.0,
            max_iterations=10,
            splice_threshold=45,
            path_precision=3,
        )

        svg_content = output_path.read_text()
    finally:
        # Clean up temp files
        input_path.unlink(missing_ok=True)
        output_path.unlink(missing_ok=True)

    return Response(
        content=svg_content,
        media_type="image/svg+xml",
        headers={"Content-Disposition": "attachment; filename=vectorized.svg"},
    )
