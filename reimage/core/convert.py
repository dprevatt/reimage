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
