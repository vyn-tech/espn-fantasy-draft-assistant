"""Utilities for reading and processing screen content."""

from mss import MSS
from mss.tools import to_png
import easyocr
import cv2

from config import (
    SCREEN_LEFT,
    SCREEN_TOP,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    MONITOR_NUMBER,
    LATEST_SCREENSHOT_RAW,
    PROCESSED_SCREENSHOT
)


class ScreenReader:
    """Handles screen capture for the ESPN Fantasy Draft assistant."""

    def __init__(self):
        """Initialize the EasyOCR reader."""
        self.reader = easyocr.Reader(["en"])

    def capture_screen(self) -> str:
        """Capture the configured region of the selected monitor."""

        with MSS() as sct:
            # Get the selected monitor.
            monitor = sct.monitors[MONITOR_NUMBER]

            # Define the region relative to that monitor.
            region = {
                "left": monitor["left"] + SCREEN_LEFT,
                "top": monitor["top"] + SCREEN_TOP,
                "width": SCREEN_WIDTH,
                "height": SCREEN_HEIGHT,
            }

            # Capture only the selected region.
            screenshot = sct.grab(region)

            # Save the screenshot for testing.
            output_file = LATEST_SCREENSHOT_RAW

            to_png(
                screenshot.rgb,
                screenshot.size,
                output=output_file,
            )

        return output_file

    def extract_text(self, image_path: str) -> list[str]:
        """Extract text from a screenshot using EasyOCR."""

        # Load screenshot.
        image = cv2.imread(image_path)

        # Increase image size to make small ESPN text easier to read.
        image = cv2.resize(
            image,
            None,
            fx=5,
            fy=5,
            interpolation=cv2.INTER_CUBIC,
        )

        # Convert to grayscale.
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Make the background white and darker content black.
        _, processed = cv2.threshold(
            gray,
            210,                    # Threshold value
            255,                    # White value
            cv2.THRESH_BINARY
        )

        # Save the processed image for testing.
        cv2.imwrite(PROCESSED_SCREENSHOT, gray)

        # Run OCR on the processed image.
        results = self.reader.readtext(
            processed,
            detail=0,
        )

        return results

if __name__ == "__main__":
    reader = ScreenReader()

    screenshot_path = reader.capture_screen()

    print(f"Screenshot captured: {screenshot_path}")

    text = reader.extract_text(screenshot_path)

    print("OCR result:")
    print(text)