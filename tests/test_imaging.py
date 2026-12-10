from io import BytesIO
import unittest

from PIL import Image

from apps.laptop.capture_service.imaging import InvalidJpegError, inspect_jpeg


class InspectJpegTests(unittest.TestCase):
    def make_image(self, image_format: str) -> bytes:
        output = BytesIO()
        Image.new("RGB", (32, 24), color=(20, 80, 140)).save(output, format=image_format)
        return output.getvalue()

    def test_accepts_valid_jpeg(self) -> None:
        self.assertEqual(inspect_jpeg(self.make_image("JPEG")), (32, 24))

    def test_rejects_png(self) -> None:
        with self.assertRaises(InvalidJpegError):
            inspect_jpeg(self.make_image("PNG"))

    def test_rejects_corrupt_payload(self) -> None:
        with self.assertRaises(InvalidJpegError):
            inspect_jpeg(b"not an image")

    def test_rejects_empty_payload(self) -> None:
        with self.assertRaises(InvalidJpegError):
            inspect_jpeg(b"")


if __name__ == "__main__":
    unittest.main()
