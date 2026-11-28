"""A colour-accurate flat button for macOS.

On macOS, ``tk.Button`` is drawn by the native Aqua theme and ignores ``bg``,
so the app's dark graphite-and-gold theme would render as white system
buttons. ``FlatButton`` is a ``tk.Label`` that implements the subset of the
``tk.Button`` API the app uses: ``command``, ``state``, hover/pressed colours,
``invoke`` and ``configure``.
"""

import tkinter as tk


class FlatButton(tk.Label):
    def __init__(self, master=None, cnf=None, **options):
        options = {**(cnf or {}), **options}
        self._command = options.pop("command", None)
        self._active_bg = options.pop("activebackground", None)
        self._active_fg = options.pop("activeforeground", None)
        state = options.pop("state", tk.NORMAL)
        options.setdefault("relief", tk.FLAT)
        options.setdefault("bd", 0)
        super().__init__(master, **options)
        self._normal_bg = self.cget("bg")
        self._normal_fg = self.cget("fg")
        self._hover = False
        self._pressed = False
        self._state = tk.NORMAL
        self.bind("<Enter>", self._on_enter, add="+")
        self.bind("<Leave>", self._on_leave, add="+")
        self.bind("<ButtonPress-1>", self._on_press, add="+")
        self.bind("<ButtonRelease-1>", self._on_release, add="+")
        if state != tk.NORMAL:
            self.configure(state=state)

    def configure(self, cnf=None, **options):
        options = {**(cnf or {}), **options}
        if not options:
            return super().configure()
        if "command" in options:
            self._command = options.pop("command")
        if "activebackground" in options:
            self._active_bg = options.pop("activebackground")
        if "activeforeground" in options:
            self._active_fg = options.pop("activeforeground")
        for key in ("bg", "background"):
            if key in options:
                self._normal_bg = options[key]
        for key in ("fg", "foreground"):
            if key in options:
                self._normal_fg = options[key]
        if "state" in options:
            self._state = options["state"]
            if self._state == tk.DISABLED:
                self._hover = False
                self._pressed = False
        result = super().configure(**options)
        self._refresh_colors()
        return result

    config = configure

    def invoke(self):
        if self._state == tk.DISABLED or self._command is None:
            return None
        return self._command()

    def _refresh_colors(self):
        if self._state == tk.DISABLED:
            try:
                super().configure(bg=self._normal_bg)
            except tk.TclError:
                pass
            return
        highlighted = self._hover or self._pressed
        bg = self._active_bg if highlighted and self._active_bg else self._normal_bg
        fg = self._active_fg if highlighted and self._active_fg else self._normal_fg
        try:
            super().configure(bg=bg, fg=fg)
        except tk.TclError:
            pass

    def _on_enter(self, _event):
        self._hover = True
        self._refresh_colors()

    def _on_leave(self, _event):
        self._hover = False
        self._pressed = False
        self._refresh_colors()

    def _on_press(self, _event):
        if self._state == tk.DISABLED:
            return
        self._pressed = True
        self._refresh_colors()

    def _on_release(self, event):
        was_pressed = self._pressed
        self._pressed = False
        if not was_pressed or self._state == tk.DISABLED:
            return
        inside = 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height()
        if inside:
            self.invoke()
        if self.winfo_exists():
            self._refresh_colors()
