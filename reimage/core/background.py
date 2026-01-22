"""Background removal using rembg."""
from pathlib import Path
from typing import Tuple, Union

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
