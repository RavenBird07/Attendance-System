"""
gui/popup.py — Auto-dismiss info/error popups.
"""
import customtkinter as ctk


def _center(win: ctk.CTkToplevel, w: int = 340, h: int = 160):
    win.update_idletasks()
    sx = win.winfo_screenwidth()
    sy = win.winfo_screenheight()
    x = (sx - w) // 2
    y = (sy - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


def show_info(title: str, message: str, auto_close_ms: int = 3000):
    """Green-themed success popup that closes automatically."""
    win = ctk.CTkToplevel()
    win.title(title)
    win.resizable(False, False)
    win.attributes("-topmost", True)
    win.configure(fg_color="#1e3a2f")
    _center(win)

    ctk.CTkLabel(win, text="✓", font=ctk.CTkFont(size=36, weight="bold"),
                 text_color="#34a853").pack(pady=(18, 4))
    ctk.CTkLabel(win, text=message, font=ctk.CTkFont(size=13),
                 text_color="white", wraplength=300).pack(pady=(0, 18))

    win.after(auto_close_ms, win.destroy)


def show_error(title: str, message: str):
    """Red-themed error popup with an OK button."""
    win = ctk.CTkToplevel()
    win.title(title)
    win.resizable(False, False)
    win.attributes("-topmost", True)
    win.configure(fg_color="#3a1e1e")
    _center(win)

    ctk.CTkLabel(win, text="✗", font=ctk.CTkFont(size=36, weight="bold"),
                 text_color="#ea4335").pack(pady=(18, 4))
    ctk.CTkLabel(win, text=message, font=ctk.CTkFont(size=13),
                 text_color="white", wraplength=300).pack(pady=(0, 12))
    ctk.CTkButton(win, text="OK", command=win.destroy,
                  fg_color="#ea4335", hover_color="#b31412",
                  width=80).pack(pady=(0, 14))
