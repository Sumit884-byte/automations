import subprocess
from pynput import keyboard

last_selection = ""
backspace_pressed_since_selection = False

def get_primary_selection():
    try:
        result = subprocess.run(
            ["xclip", "-o", "-selection", "primary"],
            capture_output=True, text=True
        )
        return result.stdout.strip()
    except Exception:
        return ""

def copy_to_clipboard(text):
    try:
        process = subprocess.Popen(
            ["xclip", "-selection", "clipboard"],
            stdin=subprocess.PIPE
        )
        process.communicate(input=text.encode("utf-8"))
    except Exception as e:
        print("Clipboard error:", e)

def on_press(key):
    global backspace_pressed_since_selection
    try:
        if key == keyboard.Key.backspace:
            backspace_pressed_since_selection = True
        # Detect paste keys: Ctrl+V or Shift+Insert
        elif key == keyboard.KeyCode.from_char('v') and current_ctrl:
            handle_paste()
        elif key == keyboard.Key.insert and current_shift:
            handle_paste()
        # Update modifier states
        update_modifiers(key, True)
    except Exception as e:
        print("Key press error:", e)

def on_release(key):
    # Update modifier states
    update_modifiers(key, False)

# Track modifier keys
current_ctrl = False
current_shift = False
def update_modifiers(key, pressed):
    global current_ctrl, current_shift
    if key in [keyboard.Key.ctrl_l, keyboard.Key.ctrl_r]:
        current_ctrl = pressed
    elif key in [keyboard.Key.shift, keyboard.Key.shift_r, keyboard.Key.shift_l]:
        current_shift = pressed

def handle_paste():
    global last_selection, backspace_pressed_since_selection
    if last_selection and not backspace_pressed_since_selection:
        copy_to_clipboard(last_selection)
        print(f"[COPIED on paste] {last_selection}")
    else:
        print(f"[IGNORED paste due to backspace] {last_selection}")
    # Reset backspace flag after paste
    backspace_pressed_since_selection = False

if __name__ == "__main__":
    print("Monitoring selections and paste keys... (Linux/X11 only)")

    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()

    while True:
        try:
            current_selection = get_primary_selection()
            if current_selection != last_selection and current_selection:
                last_selection = current_selection
                backspace_pressed_since_selection = False
        except KeyboardInterrupt:
            break