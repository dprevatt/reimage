"""Background removal using rembg."""
from pathlib import Path
from typing import Tuple, Union

from PIL import Image
from rembg import remove, new_session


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
