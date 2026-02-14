import sys
import json
import time
import random
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    from pynput.mouse import Controller, Listener, Button
except Exception as e:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror(
        "Startup Error",
        "pynput is not installed.\n\nRun:\n\npip install pynput\n\n"
        f"Error:\n{e}"
    )
    sys.exit(1)


mouse = Controller()
running = True

left_down = False
right_down = False
aim_active = False


def on_click(x, y, button, pressed):
    global left_down, right_down
    if button == Button.left:
        left_down = pressed
    elif button == Button.right:
        right_down = pressed


Listener(on_click=on_click, daemon=True).start()


root = tk.Tk()
root.title("fish recoil testingl")
root.geometry("720x650")
root.configure(bg="#ffffff")
root.resizable(False, False)


theme = {
    "bg": "#ffffff",
    "panel": "#f2f6ff",
    "accent": "#1e6cff",
    "text": "#000000",
    "active": "#1e6cff",
    "inactive": "#cc3333"
}


style = ttk.Style()
style.theme_use("default")
style.configure("TNotebook", background=theme["bg"], borderwidth=0)
style.configure(
    "TNotebook.Tab",
    background=theme["panel"],
    foreground=theme["text"],
    padding=[10, 5]
)
style.map(
    "TNotebook.Tab",
    background=[("selected", theme["accent"])],
    foreground=[("selected", "#ffffff")]
)
style.configure("TFrame", background=theme["bg"])
style.configure("TCheckbutton", background=theme["bg"], foreground=theme["text"])


master_on = tk.BooleanVar(value=True)
advanced_mode = tk.BooleanVar(value=False)
humanize_on = tk.BooleanVar(value=True)
smoothing = tk.DoubleVar(value=0.15)

multipliers = {
    "vertical": tk.DoubleVar(value=1.0),
    "horizontal": tk.DoubleVar(value=1.0)
}

sliders = {
    "Up": tk.IntVar(value=0),
    "Down": tk.IntVar(value=0),
    "Left": tk.IntVar(value=0),
    "Right": tk.IntVar(value=0)
}


def recoil_engine():
    global aim_active
    time.sleep(1.0)

    smooth_x = 0.0
    smooth_y = 0.0

    while running:
        try:
            aiming = master_on.get() and left_down and right_down

            if aiming and not aim_active:
                smooth_x = 0.0
                smooth_y = 0.0
                aim_active = True

            if not aiming:
                aim_active = False
                time.sleep(0.01)
                continue

            target_x = (
                sliders["Right"].get() - sliders["Left"].get()
            ) * multipliers["horizontal"].get()

            target_y = (
                sliders["Down"].get() - sliders["Up"].get()
            ) * multipliers["vertical"].get()

            if humanize_on.get():
                if target_x != 0:
                    j = random.uniform(0, 0.4)
                    target_x += j if target_x > 0 else -j
                if target_y != 0:
                    j = random.uniform(0, 0.4)
                    target_y += j if target_y > 0 else -j

            s = max(0.01, smoothing.get())
            smooth_x += (target_x - smooth_x) * s
            smooth_y += (target_y - smooth_y) * s

            if abs(smooth_x) < 0.01:
                smooth_x = 0.0
            if abs(smooth_y) < 0.01:
                smooth_y = 0.0

            dx = int(smooth_x)
            dy = int(smooth_y)

            if dx or dy:
                mouse.move(dx, dy)
                smooth_x -= dx
                smooth_y -= dy

            time.sleep(0.01)

        except Exception:
            time.sleep(0.02)


threading.Thread(target=recoil_engine, daemon=True).start()


canvas = tk.Canvas(root, width=720, height=650, bg=theme["bg"], highlightthickness=0)
canvas.pack(fill="both", expand=True)

main = tk.Frame(canvas, bg=theme["bg"], padx=20, pady=20)
canvas.create_window(360, 325, window=main)


tk.Label(
    main,
    text="Fish Recoil",
    fg=theme["accent"],
    bg=theme["bg"],
    font=("Arial", 22, "bold")
).pack(pady=(0, 10))


notebook = ttk.Notebook(main)
notebook.pack()


recoil_tab = tk.Frame(notebook, bg=theme["bg"])
notebook.add(recoil_tab, text="RECOIL")

scale_widgets = {}
label_widgets = {}


def create_slider(parent, name):
    frame = tk.Frame(parent, bg=theme["bg"])
    frame.pack(fill="x", pady=4)

    tk.Label(frame, text=name, fg=theme["accent"], bg=theme["bg"], width=8).pack(side="left")

    value_label = tk.Label(frame, text="0", fg=theme["text"], bg=theme["bg"], width=4)
    value_label.pack(side="right")

    def update(v):
        v = int(float(v))
        sliders[name].set(v)
        value_label.config(text=str(v))

    scale = ttk.Scale(
        frame,
        from_=0,
        to=20,
        orient="horizontal",
        length=350,
        command=update
    )
    scale.pack(padx=10)

    scale_widgets[name] = scale
    label_widgets[name] = value_label


for d in ["Up", "Down", "Left", "Right"]:
    create_slider(recoil_tab, d)


settings_tab = tk.Frame(notebook, bg=theme["bg"])
notebook.add(settings_tab, text="SETTINGS")


def apply_advanced():
    max_val = 100 if advanced_mode.get() else 20
    for s in scale_widgets.values():
        s.config(to=max_val)
        s.set(min(s.get(), max_val))


ttk.Checkbutton(
    settings_tab,
    text="Advanced Mode (Max 100)",
    variable=advanced_mode,
    command=apply_advanced
).pack(anchor="w", pady=5)

ttk.Checkbutton(
    settings_tab,
    text="Enable Humanize",
    variable=humanize_on
).pack(anchor="w", pady=5)

tk.Label(settings_tab, text="Smoothing", fg=theme["accent"], bg=theme["bg"]).pack(anchor="w")
ttk.Scale(settings_tab, from_=0.01, to=0.5, variable=smoothing, length=350).pack()

tk.Label(settings_tab, text="Vertical Multiplier", bg=theme["bg"]).pack(anchor="w")
ttk.Scale(settings_tab, from_=0.1, to=5.0, variable=multipliers["vertical"], length=350).pack()

tk.Label(settings_tab, text="Horizontal Multiplier", bg=theme["bg"]).pack(anchor="w")
ttk.Scale(settings_tab, from_=0.1, to=5.0, variable=multipliers["horizontal"], length=350).pack()


profile_tab = tk.Frame(notebook, bg=theme["bg"])
notebook.add(profile_tab, text="PROFILES")


def save_profile():
    data = {
        "sliders": {k: v.get() for k, v in sliders.items()},
        "multipliers": {k: v.get() for k, v in multipliers.items()},
        "advanced": advanced_mode.get(),
        "humanize": humanize_on.get(),
        "smoothing": smoothing.get()
    }
    path = filedialog.asksaveasfilename(defaultextension=".json")
    if path:
        with open(path, "w") as f:
            json.dump(data, f, indent=2)


def load_profile():
    path = filedialog.askopenfilename()
    if not path:
        return

    with open(path, "r") as f:
        data = json.load(f)

    advanced_mode.set(data.get("advanced", False))
    humanize_on.set(data.get("humanize", True))
    smoothing.set(data.get("smoothing", 0.15))
    apply_advanced()

    for k, v in data["sliders"].items():
        sliders[k].set(v)
        scale_widgets[k].set(v)
        label_widgets[k].config(text=str(v))

    for k, v in data["multipliers"].items():
        multipliers[k].set(v)


ttk.Button(profile_tab, text="Save Profile", command=save_profile).pack(fill="x", pady=5)
ttk.Button(profile_tab, text="Load Profile", command=load_profile).pack(fill="x", pady=5)


status = tk.Label(
    main,
    text="STATUS: ON",
    fg=theme["active"],
    bg=theme["bg"],
    font=("Arial", 16, "bold")
)
status.pack(pady=10)


def toggle_master(e=None):
    master_on.set(not master_on.get())
    status.config(
        text=f"STATUS: {'ON' if master_on.get() else 'OFF'}",
        fg=theme["active"] if master_on.get() else theme["inactive"]
    )


root.bind("<F1>", toggle_master)

tk.Label(
    main,
    text="Fish Recoil | F1: Master Toggle | Hold LMB + RMB to activate",
    fg="#555",
    bg=theme["bg"]
).pack()


def on_close():
    global running
    running = False
    root.destroy()


root.protocol("WM_DELETE_WINDOW", on_close)
root.mainloop()


