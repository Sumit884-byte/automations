import pyautogui
from PIL import ImageGrab, ImageChops
import time


def get_cursor_image_and_position():
    """Captures a small region around the current mouse position and returns the image and position."""
    x, y = pyautogui.position()
    # Capture a 32x32 pixel area around the mouse
    region = (x - 16, y - 16, x + 16, y + 16)
    try:
        return ImageGrab.grab(region), (x, y)
    except Exception as e:
        print(f"Error capturing image: {e}")
        return None, (x, y)


def images_are_different(img1, img2):
    """Compares two images to check for differences."""
    if not img1 or not img2 or img1.mode != img2.mode or img1.size != img2.size:
        return True

    diff = ImageChops.difference(img1.convert('RGB'), img2.convert('RGB'))
    return diff.getbbox() is not None


def main():
    print("Monitoring for cursor shape changes. Press Ctrl-C to exit.")

    last_cursor_image = None
    last_position = None

    try:
        while True:
            current_cursor_image, current_position = get_cursor_image_and_position()

            # Only proceed if the mouse has moved or it's the first run
            if current_position != last_position:
                if last_cursor_image and images_are_different(last_cursor_image, current_cursor_image):
                    print(f"Cursor shape changed at {current_position}! Clicking...")
                    pyautogui.click()
                    time.sleep(1)  # Add a delay to prevent rapid-fire clicks

                last_cursor_image = current_cursor_image
                last_position = current_position

            time.sleep(0.1)  # Check for changes every 0.1 seconds

    except KeyboardInterrupt:
        print("Monitoring stopped.")


if __name__ == "__main__":
    main()