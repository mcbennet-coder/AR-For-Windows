"""Advanced Reboot - Windows GUI, dark theme (tkinter, English interface).

Run:  python reboot_menu_gui.py
Requests Administrator rights automatically (UAC prompt).
"""

import ctypes
import subprocess
import sys
import tkinter as tk
from tkinter import ttk

DELAY = "5"  # seconds before reboot (gives time to cancel)
CREATE_NO_WINDOW = 0x08000000

# ----------------------------------------------------------------------
# Dark palette
# ----------------------------------------------------------------------
BG = "#1b1b1f"
SURFACE = "#26262b"
BTN = "#2f2f36"
BTN_HOVER = "#3a3a43"
BTN_PRESSED = "#45454f"
BORDER = "#3c3c45"
FG = "#e8e8ec"
MUTED = "#8d8d98"
ACCENT = "#3b82f6"
ACCENT_HOVER = "#5a98ff"
DANGER = "#ef4444"
FONT = "Segoe UI"


# ----------------------------------------------------------------------
# Admin handling
# ----------------------------------------------------------------------
def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> None:
    """Restart this program with a UAC elevation prompt."""
    if getattr(sys, "frozen", False):  # packaged .exe
        exe, params = sys.executable, " ".join(f'"{a}"' for a in sys.argv[1:])
    else:
        exe = sys.executable
        params = " ".join(f'"{a}"' for a in sys.argv)
    ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)


# ----------------------------------------------------------------------
# Command helper
# ----------------------------------------------------------------------
def run(cmd: list[str]) -> tuple[bool, str]:
    """Run a command without a console window. Returns (success, output)."""
    try:
        r = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            creationflags=CREATE_NO_WINDOW,
        )
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return False, f"Command not found: {cmd[0]}"


# ----------------------------------------------------------------------
# Dark title bar (Windows 10 1809+ / Windows 11)
# ----------------------------------------------------------------------
def set_dark_titlebar(window: tk.Misc) -> None:
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        value = ctypes.c_int(1)
        for attr in (20, 19):  # DWMWA_USE_IMMERSIVE_DARK_MODE (new / old builds)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, attr, ctypes.byref(value), ctypes.sizeof(value)
            )
        # Force the title bar to redraw
        window.withdraw()
        window.deiconify()
    except Exception:
        pass


def center_on(window: tk.Toplevel | tk.Tk, parent: tk.Misc | None = None) -> None:
    window.update_idletasks()
    w, h = window.winfo_reqwidth(), window.winfo_reqheight()
    if parent is not None:
        x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
    else:
        x = (window.winfo_screenwidth() - w) // 2
        y = (window.winfo_screenheight() - h) // 3
    window.geometry(f"+{max(x, 0)}+{max(y, 0)}")


# ----------------------------------------------------------------------
# Custom dark dialog (native message boxes cannot be themed)
# ----------------------------------------------------------------------
class DarkDialog(tk.Toplevel):
    def __init__(self, parent, title, message, buttons, kind="info"):
        super().__init__(parent)
        self.result = None
        self.withdraw()
        self.title(title)
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(parent)

        icon_color = {"info": ACCENT, "question": ACCENT, "error": DANGER}[kind]
        icon_char = {"info": "i", "question": "?", "error": "!"}[kind]

        body = tk.Frame(self, bg=BG)
        body.pack(padx=22, pady=(20, 8))

        icon = tk.Canvas(body, width=40, height=40, bg=BG, highlightthickness=0)
        icon.create_oval(3, 3, 37, 37, fill=icon_color, outline="")
        icon.create_text(20, 20, text=icon_char, fill="white", font=(FONT, 16, "bold"))
        icon.grid(row=0, column=0, sticky="n", padx=(0, 14))

        tk.Label(
            body,
            text=message,
            bg=BG,
            fg=FG,
            font=(FONT, 10),
            justify="left",
            wraplength=340,
        ).grid(row=0, column=1, sticky="w")

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=22, pady=(10, 18))
        for i, (text, value, primary) in enumerate(reversed(buttons)):
            ttk.Button(
                bar,
                text=text,
                width=10,
                style="Accent.TButton" if primary else "Action.TButton",
                command=lambda v=value: self._close(v),
            ).pack(side="right", padx=(8 if i else 0, 0))

        self.bind("<Escape>", lambda _e: self._close(None))
        self.bind("<Return>", lambda _e: self._close(buttons[-1][1] if len(buttons) > 1 else buttons[0][1]))
        self.protocol("WM_DELETE_WINDOW", lambda: self._close(None))

        center_on(self, parent)
        self.deiconify()
        set_dark_titlebar(self)
        self.grab_set()
        self.focus_set()
        self.wait_window()

    def _close(self, value):
        self.result = value
        self.destroy()


def ask_yes_no(parent, title, message) -> bool:
    d = DarkDialog(
        parent, title, message,
        [("Cancel", False, False), ("Yes", True, True)],
        kind="question",
    )
    return bool(d.result)


def show_info(parent, title, message) -> None:
    DarkDialog(parent, title, message, [("OK", True, True)], kind="info")


def show_error(parent, title, message) -> None:
    DarkDialog(parent, title, message, [("OK", True, True)], kind="error")


# ----------------------------------------------------------------------
# Application
# ----------------------------------------------------------------------
class RebootApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.withdraw()
        self.title("Advanced Reboot")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._setup_style()

        frame = tk.Frame(self, bg=BG)
        frame.grid(row=0, column=0, padx=24, pady=22)

        tk.Label(
            frame, text="Advanced Reboot", bg=BG, fg=FG, font=(FONT, 17, "bold")
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            frame,
            text="Choose how the computer should restart.",
            bg=BG, fg=MUTED, font=(FONT, 9),
        ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        row = 2
        for text, cmd in [
            ("Reboot into UEFI firmware settings", self.uefi),
            ('Reboot into boot menu (Advanced Startup → "Use a device")', self.boot_menu),
            ("Reboot into Safe Mode with Command Prompt (CLI)", self.cli),
            ("Normal reboot", self.normal),
        ]:
            ttk.Button(
                frame, text=text, style="Action.TButton", width=56, command=cmd
            ).grid(row=row, column=0, pady=3)
            row += 1

        ttk.Separator(frame, style="Dark.TSeparator").grid(
            row=row, column=0, sticky="ew", pady=12
        )
        row += 1

        for text, cmd in [
            ("Restore normal boot mode (remove Safe Mode flag)", self.restore),
            ("Cancel pending reboot", self.cancel),
        ]:
            ttk.Button(
                frame, text=text, style="Action.TButton", width=56, command=cmd
            ).grid(row=row, column=0, pady=3)
            row += 1

        footer = tk.Frame(frame, bg=BG)
        footer.grid(row=row, column=0, sticky="ew", pady=(14, 0))
        self.status = tk.StringVar(value="Created by Kevin McBennet")
        tk.Label(
            footer, textvariable=self.status, bg=BG, fg=MUTED, font=(FONT, 9)
        ).pack(side="left")
        ttk.Button(
            footer, text="Exit", width=10, style="Action.TButton", command=self.destroy
        ).pack(side="right")

        center_on(self)
        self.deiconify()
        set_dark_titlebar(self)

    # ------------------------------------------------------------------
    def _setup_style(self) -> None:
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure(
            "Action.TButton",
            background=BTN, foreground=FG, bordercolor=BORDER,
            lightcolor=BTN, darkcolor=BTN, focuscolor=BTN,
            font=(FONT, 10), padding=(10, 8), relief="flat",
        )
        s.map(
            "Action.TButton",
            background=[("pressed", BTN_PRESSED), ("active", BTN_HOVER)],
            lightcolor=[("pressed", BTN_PRESSED), ("active", BTN_HOVER)],
            darkcolor=[("pressed", BTN_PRESSED), ("active", BTN_HOVER)],
            bordercolor=[("active", ACCENT)],
        )

        s.configure(
            "Accent.TButton",
            background=ACCENT, foreground="white", bordercolor=ACCENT,
            lightcolor=ACCENT, darkcolor=ACCENT, focuscolor=ACCENT,
            font=(FONT, 10, "bold"), padding=(10, 6), relief="flat",
        )
        s.map(
            "Accent.TButton",
            background=[("active", ACCENT_HOVER)],
            lightcolor=[("active", ACCENT_HOVER)],
            darkcolor=[("active", ACCENT_HOVER)],
            bordercolor=[("active", ACCENT_HOVER)],
        )

        s.configure("Dark.TSeparator", background=BORDER)

    # ------------------------------------------------------------------
    def reboot_started(self, text: str) -> None:
        self.status.set(text)
        show_info(
            self,
            "Reboot scheduled",
            f"{text}\n\nUse \"Cancel pending reboot\" within {DELAY} seconds to abort.",
        )

    def fail(self, text: str) -> None:
        self.status.set("Error.")
        show_error(self, "Error", text)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def uefi(self) -> None:
        if not ask_yes_no(self, "Confirm", "Reboot into UEFI firmware settings now?"):
            return
        ok, out = run(["shutdown", "/r", "/fw", "/t", DELAY])
        if ok:
            self.reboot_started(f"Rebooting into UEFI in {DELAY} seconds...")
        else:
            self.fail(
                "Failed to reboot into UEFI.\n"
                "The system may not be booted in UEFI mode.\n\n" + out
            )

    def boot_menu(self) -> None:
        if not ask_yes_no(
            self, "Confirm",
            "Reboot into the Advanced Startup menu now?\n\n"
            'Choose "Use a device" there to pick a boot device.',
        ):
            return
        ok, out = run(["shutdown", "/r", "/o", "/t", DELAY])
        if ok:
            self.reboot_started(f"Rebooting into Advanced Startup in {DELAY} seconds...")
        else:
            self.fail("Failed to start Advanced Startup.\n\n" + out)

    def cli(self) -> None:
        if not ask_yes_no(
            self, "Confirm",
            "Reboot into Safe Mode with Command Prompt?\n\n"
            "The computer will keep booting into Safe Mode until you use "
            '"Restore normal boot mode".',
        ):
            return
        ok1, out1 = run(["bcdedit", "/set", "{current}", "safeboot", "minimal"])
        ok2, out2 = run(["bcdedit", "/set", "{current}", "safebootalternateshell", "yes"])
        if not (ok1 and ok2):
            self.fail("Failed to modify boot configuration.\n\n" + (out1 or out2))
            return
        ok, out = run(["shutdown", "/r", "/t", DELAY])
        if ok:
            self.reboot_started(f"Rebooting into Safe Mode (CLI) in {DELAY} seconds...")
        else:
            self.fail("Failed to start reboot.\n\n" + out)

    def normal(self) -> None:
        if not ask_yes_no(self, "Confirm", "Reboot the computer now?"):
            return
        ok, out = run(["shutdown", "/r", "/t", DELAY])
        if ok:
            self.reboot_started(f"Rebooting in {DELAY} seconds...")
        else:
            self.fail("Failed to start reboot.\n\n" + out)

    def restore(self) -> None:
        run(["bcdedit", "/deletevalue", "{current}", "safeboot"])
        run(["bcdedit", "/deletevalue", "{current}", "safebootalternateshell"])
        self.status.set("Normal boot mode restored.")
        show_info(self, "Done", "Normal boot mode restored.")

    def cancel(self) -> None:
        ok, _ = run(["shutdown", "/a"])
        if ok:
            self.status.set("Pending reboot cancelled.")
            show_info(self, "Cancelled", "Pending reboot was cancelled.")
        else:
            self.status.set("Nothing to cancel.")
            show_info(self, "Nothing to cancel", "There is no reboot in progress.")


def main() -> None:
    if sys.platform != "win32":
        print("This program is for Windows only.")
        sys.exit(1)

    if not is_admin():
        relaunch_as_admin()
        sys.exit(0)

    RebootApp().mainloop()


if __name__ == "__main__":
    main()
