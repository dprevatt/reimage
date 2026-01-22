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
