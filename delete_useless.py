import os

def cleanup_files(directory="/home/s/Downloads", dry_run=True):
    # Target extensions
    targets = (".zip", ".deb", ".tar.gz")
    
    count = 0
    print(f"Scanning directory: {os.path.abspath(directory)}")
    if dry_run:
        print("--- DRY RUN MODE: No files will be deleted ---")
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(targets):
                file_path = os.path.join(root, file)
                try:
                    if dry_run:
                        print(f"Would delete: {file_path}")
                    else:
                        os.remove(file_path)
                        print(f"Deleted: {file_path}")
                    count += 1
                except Exception as e:
                    print(f"Error processing {file_path}: {e}")

    print("---")
    if dry_run:
        print(f"Dry run complete. Found {count} files to delete.")
        print("Set 'dry_run=False' in the script to actually delete them.")
    else:
        print(f"Cleanup complete. Total files deleted: {count}")

if __name__ == "__main__":
    # Change "." to a specific path if you don't want to run it in the current folder
    # Change dry_run to False ONLY when you are ready to delete
    cleanup_files(directory="/home/s/Downloads", dry_run=False)