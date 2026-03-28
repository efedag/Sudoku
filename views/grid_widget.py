import random
import tkinter as tk
from typing import Callable, Optional, Set, Tuple

from utils.constants import (
    DARK_THEME,
    DEFAULT_CELL_SIZE,
    FONT_FAMILY,
    GRID_PADDING,
    LIGHT_THEME,
    THICK_LINE,
    THIN_LINE,
)


class SudokuGrid(tk.Canvas):

    def __init__(
        self,
        parent,
        controller,
        theme_name: str = "dark",
        on_cell_click: Optional[Callable] = None,
    ):
        self.cell_size = DEFAULT_CELL_SIZE
        self.padding = GRID_PADDING
        self.controller = controller
        self.on_cell_click = on_cell_click
        self.theme = DARK_THEME if theme_name == "dark" else LIGHT_THEME

        self._recompute()

        super().__init__(
            parent,
            width=self.total_size,
            height=self.total_size,
            bg=self.theme["grid_bg"],
            highlightthickness=0,
            bd=0,
        )

        self.hover_cell: Optional[Tuple[int, int]] = None
        self._anim_ids: list = []
        self._animating_cell: Optional[Tuple[int, int]] = None

        self.bind("<Button-1>", self._on_click)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", self._on_leave)

    # ── Sizing helpers ───────────────────────────────────────

    def _recompute(self):
        cs = self.cell_size
        self.positions = [self.padding + i * cs for i in range(9)]
        self.total_size = self.padding * 2 + 9 * cs
        self._fs_fixed = max(12, int(cs * 0.38))
        self._fs_user = max(11, int(cs * 0.35))
        self._fs_notes = max(7, int(cs * 0.16))
        self._sel_width = max(2, int(cs * 0.05))
        self._sel_inset = max(1, int(cs * 0.035))

    def resize(self, new_cell_size: int):
        self._cancel_animations()
        self.cell_size = new_cell_size
        self._recompute()
        self.configure(width=self.total_size, height=self.total_size)
        self.draw()

    def set_theme(self, theme_name: str):
        self.theme = DARK_THEME if theme_name == "dark" else LIGHT_THEME
        self.configure(bg=self.theme["grid_bg"])
        self.draw()

    # ── Pixel ↔ cell mapping ────────────────────────────────

    def _cell_from_pixel(
        self, x: int, y: int
    ) -> Optional[Tuple[int, int]]:
        col = row = None
        for i, pos in enumerate(self.positions):
            if pos <= x < pos + self.cell_size:
                col = i
            if pos <= y < pos + self.cell_size:
                row = i
        if row is not None and col is not None:
            return (row, col)
        return None

    # ── Input events ────────────────────────────────────────

    def _on_click(self, event):
        cell = self._cell_from_pixel(event.x, event.y)
        if cell and self.on_cell_click:
            self.on_cell_click(cell[0], cell[1])

    def _on_motion(self, event):
        cell = self._cell_from_pixel(event.x, event.y)
        if cell != self.hover_cell:
            self.hover_cell = cell
            self.draw()

    def _on_leave(self, _event):
        if self.hover_cell is not None:
            self.hover_cell = None
            self.draw()

    # ── Drawing ─────────────────────────────────────────────

    def draw(self):
        self.delete("grid")
        self._draw_cells()
        self._draw_grid_lines()
        self._draw_numbers()
        self._draw_notes()
        self._draw_selection_border()

    def _draw_cells(self):
        selected = self.controller.selected_cell
        conflicts: Set[Tuple[int, int]] = set(
            map(tuple, self.controller.conflict_cells)
        )
        cs = self.cell_size
        for row in range(9):
            for col in range(9):
                x = self.positions[col]
                y = self.positions[row]
                color = self._cell_color(row, col, selected, conflicts)
                self.create_rectangle(
                    x, y, x + cs, y + cs,
                    fill=color, outline="", tags="grid",
                )

    def _cell_color(self, row, col, selected, conflicts):
        if (row, col) in conflicts:
            return self.theme["cell_error"]
        if selected and (row, col) == selected:
            return self.theme["cell_selected"]
        if selected:
            sr, sc = selected
            sv = self.controller.board.get_value(sr, sc)
            cv = self.controller.board.get_value(row, col)
            if sv != 0 and cv == sv:
                return self.theme["number_highlight_bg"]
            if (
                row == sr
                or col == sc
                or (row // 3 == sr // 3 and col // 3 == sc // 3)
            ):
                return self.theme["cell_related"]
        if self.hover_cell and (row, col) == self.hover_cell:
            return self.theme["cell_hover"]
        return self.theme["cell_bg"]

    def _draw_grid_lines(self):
        p = self.padding
        total = 9 * self.cell_size
        for i in range(10):
            pos = p + i * self.cell_size
            thick = i % 3 == 0
            width = THICK_LINE if thick else THIN_LINE
            color = (
                self.theme["grid_thick"] if thick else self.theme["grid_thin"]
            )
            self.create_line(
                p, pos, p + total, pos,
                fill=color, width=width, tags="grid",
            )
            self.create_line(
                pos, p, pos, p + total,
                fill=color, width=width, tags="grid",
            )

    def _draw_numbers(self):
        board = self.controller.board
        cs = self.cell_size
        for row in range(9):
            for col in range(9):
                if self._animating_cell == (row, col):
                    continue
                val = board.get_value(row, col)
                if val == 0:
                    continue
                cx = self.positions[col] + cs // 2
                cy = self.positions[row] + cs // 2

                is_fixed = board.is_fixed(row, col)
                is_error = not is_fixed and not board.is_correct(row, col)

                if is_error:
                    color = self.theme["text_error"]
                elif is_fixed:
                    color = self.theme["text_fixed"]
                else:
                    color = self.theme["text_user"]

                if is_fixed:
                    font = (FONT_FAMILY, self._fs_fixed, "bold")
                else:
                    font = (FONT_FAMILY, self._fs_user)

                self.create_text(
                    cx, cy, text=str(val), fill=color,
                    font=font, tags="grid",
                )

    def _draw_notes(self):
        board = self.controller.board
        note_w = self.cell_size / 3

        for row in range(9):
            for col in range(9):
                notes = board.get_notes(row, col)
                if not notes or board.get_value(row, col) != 0:
                    continue
                bx = self.positions[col]
                by = self.positions[row]

                for num in notes:
                    nr = (num - 1) // 3
                    nc = (num - 1) % 3
                    nx = bx + nc * note_w + note_w / 2
                    ny = by + nr * note_w + note_w / 2
                    self.create_text(
                        nx, ny, text=str(num),
                        fill=self.theme["text_notes"],
                        font=(FONT_FAMILY, self._fs_notes),
                        tags="grid",
                    )

    def _draw_selection_border(self):
        selected = self.controller.selected_cell
        if not selected:
            return
        row, col = selected
        x = self.positions[col]
        y = self.positions[row]
        ins = self._sel_inset
        self.create_rectangle(
            x + ins, y + ins,
            x + self.cell_size - ins, y + self.cell_size - ins,
            outline=self.theme["selected_border"],
            width=self._sel_width,
            tags="grid",
        )

    # ── Animations ──────────────────────────────────────────

    def _cancel_animations(self):
        for aid in self._anim_ids:
            try:
                self.after_cancel(aid)
            except (ValueError, tk.TclError):
                pass
        self._anim_ids.clear()
        self.delete("anim")
        self._animating_cell = None

    def animate_pop(self, row: int, col: int):
        self._cancel_animations()
        self._animating_cell = (row, col)
        self.draw()
        base = self._fs_fixed
        sizes = [base + 6, base + 4, base + 2, base, self._fs_user]
        self._pop_step(row, col, sizes, 0)

    def _pop_step(self, row, col, sizes, step):
        if step >= len(sizes):
            self._animating_cell = None
            self.draw()
            return
        val = self.controller.board.get_value(row, col)
        if val == 0:
            self._animating_cell = None
            self.draw()
            return
        cx = self.positions[col] + self.cell_size // 2
        cy = self.positions[row] + self.cell_size // 2
        self.delete("anim")
        is_fixed = self.controller.board.is_fixed(row, col)
        color = (
            self.theme["text_fixed"] if is_fixed else self.theme["text_user"]
        )
        self.create_text(
            cx, cy, text=str(val), fill=color,
            font=(FONT_FAMILY, sizes[step], "bold"), tags="anim",
        )
        aid = self.after(
            45, lambda: self._pop_step(row, col, sizes, step + 1)
        )
        self._anim_ids.append(aid)

    def animate_shake(self, row: int, col: int):
        self._cancel_animations()
        self._animating_cell = (row, col)
        self.draw()
        scale = self.cell_size / 58.0
        offsets = [
            int(v * scale)
            for v in [10, -10, 8, -8, 5, -5, 3, -3, 0]
        ]
        self._shake_step(row, col, offsets, 0)

    def _shake_step(self, row, col, offsets, step):
        if step >= len(offsets):
            self._animating_cell = None
            self.draw()
            return
        val = self.controller.board.get_value(row, col)
        if val == 0:
            self._animating_cell = None
            self.draw()
            return
        cx = self.positions[col] + self.cell_size // 2 + offsets[step]
        cy = self.positions[row] + self.cell_size // 2
        self.delete("anim")
        self.create_text(
            cx, cy, text=str(val),
            fill=self.theme["text_error"],
            font=(FONT_FAMILY, self._fs_user, "bold"), tags="anim",
        )
        aid = self.after(
            30, lambda: self._shake_step(row, col, offsets, step + 1)
        )
        self._anim_ids.append(aid)

    def animate_confetti(self):
        colors = [
            "#F38BA8", "#89B4FA", "#A6E3A1", "#F9E2AF",
            "#CBA6F7", "#94E2D5", "#FAB387", "#F2CDCD",
        ]
        ts = self.total_size
        pieces = []
        for _ in range(80):
            pieces.append({
                "x": random.uniform(0, ts),
                "y": random.uniform(-ts, -10),
                "color": random.choice(colors),
                "w": random.randint(6, 14),
                "h": random.randint(4, 8),
                "speed": random.uniform(3, 7),
                "drift": random.uniform(-1.5, 1.5),
            })
        self._confetti_step(pieces, 0)

    def _confetti_step(self, pieces, frame):
        if frame > 100:
            self.delete("confetti")
            return
        self.delete("confetti")
        ts = self.total_size
        for p in pieces:
            p["y"] += p["speed"]
            p["x"] += p["drift"]
            p["speed"] += 0.12
            if p["y"] < ts + 20:
                self.create_rectangle(
                    p["x"], p["y"],
                    p["x"] + p["w"], p["y"] + p["h"],
                    fill=p["color"], outline="", tags="confetti",
                )
        aid = self.after(
            30, lambda: self._confetti_step(pieces, frame + 1)
        )
        self._anim_ids.append(aid)
