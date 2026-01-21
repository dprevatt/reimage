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
