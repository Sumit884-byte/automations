import time
import zipfile
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

WATCH_FOLDER = "./code"  # Folder to monitor
EXTRACT_FOLDER = "./code"   # Where to put extracted files

os.makedirs(WATCH_FOLDER, exist_ok=True)
os.makedirs(EXTRACT_FOLDER, exist_ok=True)

class ZipHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        filepath = event.src_path
        if filepath.lower().endswith(".zip"):
            try:
                with zipfile.ZipFile(filepath, 'r') as zip_ref:
                    dest = os.path.join(EXTRACT_FOLDER, os.path.splitext(os.path.basename(filepath))[0])
                    os.makedirs(dest, exist_ok=True)
                    zip_ref.extractall(dest)
                    print(f"Extracted {filepath} to {dest}")
            except Exception as e:
                print(f"Failed to extract {filepath}: {e}")

if __name__ == "__main__":
    event_handler = ZipHandler()
    observer = Observer()
    observer.schedule(event_handler, WATCH_FOLDER, recursive=False)
    observer.start()
    print(f"Monitoring folder '{WATCH_FOLDER}' for new ZIP files...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

