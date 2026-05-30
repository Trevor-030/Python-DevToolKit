"""
utils/helpers.py - Shared utility functions
"""
import tkinter as tk
import customtkinter as ctk


def copy_to_clipboard(widget: ctk.CTk, text: str):
    """Copy text to system clipboard."""
    widget.clipboard_clear()
    widget.clipboard_append(text)
    widget.update()


def get_textbox_content(textbox: ctk.CTkTextbox) -> str:
    """Get all text from a CTkTextbox."""
    return textbox.get("1.0", "end-1c")


def set_textbox_content(textbox: ctk.CTkTextbox, text: str):
    """Replace all text in a CTkTextbox."""
    textbox.configure(state="normal")
    textbox.delete("1.0", "end")
    textbox.insert("1.0", text)


def make_code_font(size: int = 13) -> tuple:
    return ("Courier New", size)


def bind_ctrl_a(textbox: ctk.CTkTextbox):
    """Allow Ctrl+A to select all in a textbox."""
    def select_all(event):
        textbox.tag_add("sel", "1.0", "end")
        return "break"
    textbox._textbox.bind("<Control-a>", select_all)
    textbox._textbox.bind("<Control-A>", select_all)
