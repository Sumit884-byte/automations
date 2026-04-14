import os
import subprocess
import zipfile
import tarfile

# Configuration
TARGET_DIR = "/home/s/Downloads"
SUDO_PASSWORD = "a"

def run_sudo_command(command_list):
    """Executes a command using sudo by passing the password via stdin."""
    # -S flag allows reading the password from stdin
    full_command = ['sudo', '-S'] + command_list
    try:
        process = subprocess.Popen(
            full_command, 
            stdin=subprocess.PIPE, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE, 
            text=True
        )
        stdout, stderr = process.communicate(input=f"{SUDO_PASSWORD}\n")
        
        if process.returncode == 0:
            print(f"Successfully executed: {' '.join(command_list)}")
        else:
            print(f"Error executing {' '.join(command_list)}: {stderr.strip()}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def process_downloads():
    # Change current working directory to the target path
    try:
        os.chdir(TARGET_DIR)
        print(f"Processing files in: {TARGET_DIR}")
    except FileNotFoundError:
        print(f"Error: The directory {TARGET_DIR} does not exist.")
        return

    # List files currently in the directory
    files = [f for f in os.listdir('.') if os.path.isfile(f)]
    
    for file in files:
        file_path = os.path.join(TARGET_DIR, file)

        # Handle Debian Packages (.deb)
        if file.endswith('.deb'):
            print(f"Installing: {file}")
            run_sudo_command(['dpkg', '-i', file])
            # Optional: os.remove(file) if you want to delete .deb after install

        # Handle Zip Files (.zip)
        elif file.endswith('.zip'):
            print(f"Unzipping: {file}")
            try:
                with zipfile.ZipFile(file, 'r') as zip_ref:
                    zip_ref.extractall('.')
                os.remove(file)
                print(f"Extracted and deleted: {file}")
            except Exception as e:
                print(f"Error unzipping {file}: {e}")

        # Handle Tarballs (.tar.gz)
        elif file.endswith('.tar.gz'):
            print(f"Extracting tarball: {file}")
            try:
                with tarfile.open(file, 'r:gz') as tar_ref:
                    tar_ref.extractall('.')
                os.remove(file)
                print(f"Extracted and deleted: {file}")
            except Exception as e:
                print(f"Error extracting {file}: {e}")

if __name__ == "__main__":
    process_downloads()