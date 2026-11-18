import tkinter as tk
from tkinter import ttk


class CanvasWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)

        frame = ttk.Frame(self, padding=20, style="Debug1.TFrame")
        frame.pack(expand=True, fill="both")

        self._canvas = tk.Canvas(frame, bg="black", highlightthickness=0)
        self._canvas.pack(expand=True, fill="both")

        self._v_line_ids = self._create_lines(self._canvas, 7)
        self._h_line_ids = self._create_lines(self._canvas, 7)
        self._rect_id = self._canvas.create_rectangle(0, 0, 20, 20, outline="white", width=2)

        self._canvas.bind("<Configure>", self._on_resize)

    @staticmethod
    def _create_lines(canvas: tk.Canvas, count: int):
        ids = [canvas.create_line(0, 0, 0, 0, fill="gray") for _ in range(count)]
        return tuple(ids)

    def _update_vertical_lines(self, width, height):
        line_count = len(self._v_line_ids)
        if line_count <= 0:
            return

        padx = width / (line_count + 1)

        for index, id in enumerate(self._v_line_ids):
            x = padx * (index + 1)
            self._canvas.coords(id, x, 0, x, height)

    def _update_horizonal_lines(self, width, height):
        line_count = len(self._h_line_ids)
        if line_count <= 0:
            return

        pady = height / (line_count + 1)

        for index, id in enumerate(self._h_line_ids):
            y = pady * (index + 1)
            self._canvas.coords(id, 0, y, width, y)

    def _update_rectangle(self, width, height):
        x1 = width / 4
        y1 = height / 4

        # TODO: もっと小さい？
        # 最後の + 1 は線の幅の調整用
        x2 = x1 + width / 2 + 1
        y2 = y1 + height / 2 + 1

        self._canvas.coords(self._rect_id, x1, y1, x2, y2)

    def _on_resize(self, event: tk.Event):
        print(event)

        # TODO: ここで画像描画

        self._update_vertical_lines(event.width, event.height)
        self._update_horizonal_lines(event.width, event.height)
        self._update_rectangle(event.width, event.height)

        self._canvas.winfo_width()
