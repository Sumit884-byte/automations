import os
import shutil
import time
from datetime import datetime

# --- FOLDERS ---
WATCH_DIRS = [
    os.path.expanduser("/home/s/"),
    os.path.expanduser("/home/s/Downloads"),
    os.path.expanduser("/home/s/Projects"),
    os.path.expanduser("/home/s/Documents"),
    # Add other directories here, e.g., os.path.expanduser("~/Downloads"),
]   # Folders to watch
DOCUMENTS_DIR = os.path.expanduser("~/Documents")
IMAGES_DIR = os.path.expanduser("~/Pictures")
CODE_DIR = os.path.expanduser("~/Projects")
PY_DIR = os.path.expanduser("~/Projects/py")
VIDEOS_DIR = os.path.expanduser("~/Videos")
isos=os.path.expanduser("~/isos")

# New folder just for .txt files
TXT_DIR = os.path.join(DOCUMENTS_DIR, "TextFiles")
os.makedirs(TXT_DIR, exist_ok=True)

# --- CONFIGURATION ---
# Define mapping of target directories to sets of extensions.
# Use a list of tuples to maintain priority (first match wins).
CATEGORIES = [
    (PY_DIR, {".py"}),
    (TXT_DIR, {".txt"}),
    (DOCUMENTS_DIR, {".pdf", ".doc", ".docx", ".odt", ".rtf", ".md"}),
    (IMAGES_DIR, {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp",".avif"}),
    (VIDEOS_DIR, {".mp4",".mkv"}),
    (isos, {".iso"}),
    (CODE_DIR, {".js", ".jsx", ".java", ".c", ".cpp", ".ts", ".tsx", ".html", ".css"}),
    ("/home/s/Documents/pdf", {".pdf"})
]

def unique_destination(target_dir: str, filename: str) -> str:
    """Return a unique file path inside target_dir to avoid name collisions."""
    name, ext = os.path.splitext(filename)
    dest = os.path.join(target_dir, filename)
    if not os.path.exists(dest):
        return dest
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    new_name = f"{name}_{stamp}{ext}"
    return os.path.join(target_dir, new_name)

def move_file(file_path: str, target_dir: str):
    """Move a file safely (skip if already in target dir)."""
    # Create target directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)

    src_dir = os.path.dirname(os.path.abspath(file_path))
    target_dir_abs = os.path.abspath(target_dir)
    
    if src_dir == target_dir_abs:
        return  # already in correct folder

    filename = os.path.basename(file_path)
    # Don't move the script itself if it's in the watch folder
    if filename == os.path.basename(__file__):
        return

    dest = unique_destination(target_dir, filename)

    try:
        shutil.move(file_path, dest)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Moved: {filename} → {target_dir}")
    except Exception as e:
        print(f"Error moving {filename}: {e}")

def classify_and_move():
    """Scan WATCH_DIRS and move files based on their extension categories."""
    for watch_dir in WATCH_DIRS:
        try:
            entries = os.listdir(watch_dir)
        except FileNotFoundError:
            print(f"Watch folder not found: {watch_dir}")
            continue

        for filename in entries:
            file_path = os.path.join(watch_dir, filename)
            
            # Skip directories
            if os.path.isdir(file_path):
                continue

            ext = os.path.splitext(filename)[1].lower()

            # Find the matching category and move the file
            for target_dir, extensions in CATEGORIES:
                if ext in extensions:
                    move_file(file_path, target_dir)
                    break  # Move to the first matching category only

if __name__ == "__main__":
    print(f"Watching: {', '.join(WATCH_DIRS)}")
    while True:
        classify_and_move()
        time.sleep(5)  # check every 5 seconds



