"""
gui/widgets.py — Reusable styled widgets.
"""
import customtkinter as ctk


def make_button(parent, text: str, command, width: int = 120,
                fg_color: str = "#1a73e8", hover_color: str = "#1557b0",
                font_size: int = 14, **kwargs) -> ctk.CTkButton:
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        fg_color=fg_color,
        hover_color=hover_color,
        font=ctk.CTkFont(size=font_size, weight="bold"),
        corner_radius=8,
        **kwargs,
    )


def make_label(parent, text: str = "", font_size: int = 14,
               text_color: str = "white", **kwargs) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent,
        text=text,
        font=ctk.CTkFont(size=font_size),
        text_color=text_color,
        **kwargs,
    )
