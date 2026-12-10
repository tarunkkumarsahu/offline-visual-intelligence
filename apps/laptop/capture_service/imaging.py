"""Image validation helpers for untrusted device uploads."""

from __future__ import annotations

from io import BytesIO

from PIL import Image, UnidentifiedImageError


MAX_IMAGE_PIXELS = 40_000_000


class InvalidJpegError(ValueError):
    """Raised when an upload is not a safe, decodable JPEG image."""


def inspect_jpeg(payload: bytes) -> tuple[int, int]:
    """Validate a JPEG payload and return its (width, height)."""
    if not payload:
        raise InvalidJpegError("The image body is empty.")

    try:
        with Image.open(BytesIO(payload)) as image:
            if image.format != "JPEG":
                raise InvalidJpegError("Only JPEG frames are accepted.")
            width, height = image.size
            if width < 1 or height < 1 or width * height > MAX_IMAGE_PIXELS:
                raise InvalidJpegError("Image dimensions are invalid or too large.")
            image.verify()

        # verify() checks the file structure; reopen and fully decode it too.
        with Image.open(BytesIO(payload)) as image:
            image.load()
            return image.size
    except InvalidJpegError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise InvalidJpegError("The upload is not a valid, decodable JPEG.") from exc
