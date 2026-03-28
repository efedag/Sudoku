import customtkinter as ctk

from controllers.game_controller import GameController
from utils.constants import (
    DARK_THEME,
    DEFAULT_CELL_SIZE,
    DIFFICULTIES,
    FIXED_UI_HEIGHT,
    FONT_FAMILY,
    GRID_PADDING,
    LIGHT_THEME,
    MAX_CELL_SIZE,
    MAX_ERRORS,
    MAX_HINTS,
    MIN_CELL_SIZE,
    WINDOW_MIN_HEIGHT,
    WINDOW_MIN_WIDTH,
)
from utils.translations import TRANSLATIONS
from views.grid_widget import SudokuGrid


class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.theme_name = "dark"
        self.theme = DARK_THEME
        self.lang = "tr"
        self.t = TRANSLATIONS[self.lang]
        self._current_cell_size = DEFAULT_CELL_SIZE

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Sudoku")
        self.geometry(f"{WINDOW_MIN_WIDTH + 100}x{WINDOW_MIN_HEIGHT + 140}")
        self.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resizable(True, True)
        self.configure(fg_color=self.theme["bg"])

        self.controller = GameController()

        self._build_difficulty_maps()
        self._build_toolbar()
        self._build_status_bar()
        self._build_actions()
        self._build_numpad()
        self._build_grid()
        self._bind_keys()

        self.controller.new_game("easy")
        self._refresh()
        self._tick_timer()

        self.bind("<Configure>", self._on_resize)

    # ── Difficulty key ↔ display helpers ─────────────────────

    def _build_difficulty_maps(self):
        self._diff_display = {
            k: self.t["difficulty"][k] for k in DIFFICULTIES
        }
        self._diff_internal = {v: k for k, v in self._diff_display.items()}

    def _difficulty_key(self) -> str:
        display = self.difficulty_var.get() if hasattr(self, "difficulty_var") else ""
        return self._diff_internal.get(display, "easy")

    def _difficulty_display(self, key: str) -> str:
        return self._diff_display.get(key, key)

    # ── Build UI ────────────────────────────────────────────

    def _build_toolbar(self):
        self.toolbar = ctk.CTkFrame(
            self, fg_color=self.theme["frame_bg"], corner_radius=0
        )
        self.toolbar.pack(fill="x")

        self.title_label = ctk.CTkLabel(
            self.toolbar,
            text="  SUDOKU",
            font=(FONT_FAMILY, 22, "bold"),
            text_color=self.theme["accent"],
        )
        self.title_label.pack(side="left", padx=(15, 10), pady=12)

        self.theme_btn = ctk.CTkButton(
            self.toolbar, text="\u2600", width=40, height=40,
            font=(FONT_FAMILY, 18),
            fg_color=self.theme["button_bg"],
            hover_color=self.theme["button_hover"],
            text_color=self.theme["button_text"],
            corner_radius=10, command=self._toggle_theme,
        )
        self.theme_btn.pack(side="right", padx=(5, 15), pady=8)

        self.lang_btn = ctk.CTkButton(
            self.toolbar, text="TR", width=40, height=40,
            font=(FONT_FAMILY, 13, "bold"),
            fg_color=self.theme["button_bg"],
            hover_color=self.theme["button_hover"],
            text_color=self.theme["accent"],
            corner_radius=10, command=self._toggle_language,
        )
        self.lang_btn.pack(side="right", padx=3, pady=8)

        self.new_game_btn = ctk.CTkButton(
            self.toolbar,
            text=self.t["new_game"],
            width=100, height=36,
            font=(FONT_FAMILY, 13, "bold"),
            fg_color=self.theme["accent"],
            hover_color=self.theme["accent_hover"],
            text_color="#1E1E2E",
            corner_radius=10, command=self._on_new_game,
        )
        self.new_game_btn.pack(side="right", padx=5, pady=8)

        self.difficulty_var = ctk.StringVar(
            value=self._diff_display.get("easy", "Easy")
        )
        self.difficulty_menu = ctk.CTkOptionMenu(
            self.toolbar,
            values=list(self._diff_display.values()),
            variable=self.difficulty_var,
            width=100, height=36,
            font=(FONT_FAMILY, 13),
            fg_color=self.theme["button_bg"],
            button_color=self.theme["button_hover"],
            button_hover_color=self.theme["button_active"],
            dropdown_fg_color=self.theme["cell_bg"],
            dropdown_hover_color=self.theme["button_hover"],
            dropdown_text_color=self.theme["button_text"],
            text_color=self.theme["button_text"],
            corner_radius=10,
            command=self._on_difficulty_change,
        )
        self.difficulty_menu.pack(side="right", padx=5, pady=8)

    def _build_grid(self):
        self.grid_frame = ctk.CTkFrame(
            self, fg_color=self.theme["bg"], corner_radius=0
        )
        self.grid_frame.pack(fill="both", expand=True, pady=(10, 5))

        self.grid_widget = SudokuGrid(
            self.grid_frame,
            self.controller,
            theme_name=self.theme_name,
            on_cell_click=self._on_cell_click,
        )
        self.grid_widget.pack(expand=True)

    def _build_numpad(self):
        self.numpad_frame = ctk.CTkFrame(
            self, fg_color=self.theme["bg"], corner_radius=0
        )
        self.numpad_frame.pack(fill="x", side="bottom", padx=30, pady=(5, 5))

        self.numpad_buttons: list[ctk.CTkButton] = []
        for i in range(1, 10):
            btn = ctk.CTkButton(
                self.numpad_frame,
                text=str(i), width=50, height=50,
                font=(FONT_FAMILY, 18, "bold"),
                fg_color=self.theme["button_bg"],
                hover_color=self.theme["button_hover"],
                text_color=self.theme["button_text"],
                corner_radius=12,
                command=lambda n=i: self._on_number(n),
            )
            btn.pack(side="left", expand=True, padx=3, pady=3)
            self.numpad_buttons.append(btn)

    def _build_actions(self):
        self.action_frame = ctk.CTkFrame(
            self, fg_color=self.theme["bg"], corner_radius=0
        )
        self.action_frame.pack(fill="x", side="bottom", padx=30, pady=(0, 8))

        t = self.t
        btn_defs = [
            (t["undo"], self._on_undo, "undo"),
            (f'{t["hint"]} ({MAX_HINTS})', self._on_hint, "hint"),
            (t["note"], self._on_notes_toggle, "note"),
            (t["auto_note"], self._on_auto_notes, "autonote"),
            (t["solve"], self._on_solve, "solve"),
        ]
        self.action_buttons: dict[str, ctk.CTkButton] = {}
        for text, cmd, key in btn_defs:
            btn = ctk.CTkButton(
                self.action_frame, text=text, height=40,
                font=(FONT_FAMILY, 12),
                fg_color=self.theme["button_bg"],
                hover_color=self.theme["button_hover"],
                text_color=self.theme["button_text"],
                corner_radius=10, command=cmd,
            )
            btn.pack(side="left", expand=True, fill="x", padx=3, pady=3)
            self.action_buttons[key] = btn

    def _build_status_bar(self):
        self.status_frame = ctk.CTkFrame(
            self, fg_color=self.theme["frame_bg"],
            corner_radius=0, height=45,
        )
        self.status_frame.pack(fill="x", side="bottom")
        self.status_frame.pack_propagate(False)

        self.timer_label = ctk.CTkLabel(
            self.status_frame, text="\u23f1  00:00",
            font=(FONT_FAMILY, 14),
            text_color=self.theme["status_text"],
        )
        self.timer_label.pack(side="left", padx=20, pady=8)

        self.error_label = ctk.CTkLabel(
            self.status_frame,
            text=f"\u274c  {self.t['errors_label']}: 0/{MAX_ERRORS}",
            font=(FONT_FAMILY, 14),
            text_color=self.theme["status_text"],
        )
        self.error_label.pack(side="right", padx=20, pady=8)

        self.hint_label = ctk.CTkLabel(
            self.status_frame,
            text=f"\U0001f4a1  {self.t['hint_label']}: {MAX_HINTS}",
            font=(FONT_FAMILY, 14),
            text_color=self.theme["status_text"],
        )
        self.hint_label.pack(side="right", padx=20, pady=8)

    # ── Responsive resize ───────────────────────────────────

    def _on_resize(self, event):
        if event.widget != self or not hasattr(self, "grid_widget"):
            return
        if hasattr(self, "_resize_timer"):
            try:
                self.after_cancel(self._resize_timer)
            except ValueError:
                pass
        self._resize_timer = self.after(
            60, lambda: self._apply_resize(event.width, event.height)
        )

    def _apply_resize(self, w: int, h: int):
        self.update_idletasks()
        try:
            used = (
                self.toolbar.winfo_height()
                + self.numpad_frame.winfo_height()
                + self.action_frame.winfo_height()
                + self.status_frame.winfo_height()
                + 30
            )
        except Exception:
            used = FIXED_UI_HEIGHT
        if used < 100:
            used = FIXED_UI_HEIGHT
        avail_h = h - used
        avail_w = w - 50
        max_dim = max(0, min(avail_h, avail_w))
        new_cell = max(
            MIN_CELL_SIZE,
            min(MAX_CELL_SIZE, int((max_dim - 2 * GRID_PADDING) / 9)),
        )
        if new_cell != self._current_cell_size:
            self._current_cell_size = new_cell
            self.grid_widget.resize(new_cell)
            numpad_fs = max(12, int(new_cell * 0.31))
            for btn in self.numpad_buttons:
                btn.configure(font=(FONT_FAMILY, numpad_fs, "bold"))

    # ── Key bindings ────────────────────────────────────────

    def _bind_keys(self):
        self.bind("<Key>", self._on_key_press)
        self.bind("<Control-z>", lambda _e: self._on_undo())

    def _on_key_press(self, event):
        ch = getattr(event, "char", "")
        sym = getattr(event, "keysym", "")
        if ch and ch.isdigit() and ch != "0":
            self._on_number(int(ch))
        elif sym in ("Delete", "BackSpace"):
            self._on_delete()
        elif sym == "Up":
            self._move_selection(-1, 0)
        elif sym == "Down":
            self._move_selection(1, 0)
        elif sym == "Left":
            self._move_selection(0, -1)
        elif sym == "Right":
            self._move_selection(0, 1)

    def _move_selection(self, dr: int, dc: int):
        if self.controller.selected_cell:
            r, c = self.controller.selected_cell
            nr = max(0, min(8, r + dr))
            nc = max(0, min(8, c + dc))
            self.controller.selected_cell = (nr, nc)
        else:
            self.controller.selected_cell = (0, 0)
        self.controller.conflict_cells = []
        self._refresh()

    # ── Event handlers ──────────────────────────────────────

    def _on_cell_click(self, row: int, col: int):
        self.controller.select_cell(row, col)
        self.focus_set()
        self._refresh()

    def _on_number(self, num: int):
        result = self.controller.input_number(num)
        self.focus_set()
        self._refresh()
        if result.get("error"):
            r, c = result["row"], result["col"]
            self.grid_widget.animate_shake(r, c)
            if result.get("game_over"):
                self.after(500, self._show_game_over)
        elif result.get("action") == "place":
            r, c = result["row"], result["col"]
            self.grid_widget.animate_pop(r, c)
            if result.get("complete"):
                self.grid_widget.animate_confetti()
                self.after(1200, self._show_win)

    def _on_delete(self):
        self.controller.delete_number()
        self.focus_set()
        self._refresh()

    def _on_undo(self):
        self.controller.undo()
        self.focus_set()
        self._refresh()

    def _on_hint(self):
        result = self.controller.use_hint()
        self.focus_set()
        self._refresh()
        if result:
            r, c, _ = result
            self.grid_widget.animate_pop(r, c)
            if self.controller.game_won:
                self.grid_widget.animate_confetti()
                self.after(1200, self._show_win)

    def _on_notes_toggle(self):
        active = self.controller.toggle_note_mode()
        btn = self.action_buttons.get("note")
        if btn:
            if active:
                btn.configure(
                    fg_color=self.theme["accent"], text_color="#1E1E2E",
                )
            else:
                btn.configure(
                    fg_color=self.theme["button_bg"],
                    text_color=self.theme["button_text"],
                )
        self.focus_set()
        self._refresh()

    def _on_auto_notes(self):
        self.controller.auto_notes()
        self.focus_set()
        self._refresh()

    def _on_solve(self):
        self.controller.solve_puzzle()
        self.focus_set()
        self._refresh()

    def _on_difficulty_change(self, _value):
        self._on_new_game()

    def _on_new_game(self):
        self.configure(cursor="wait")
        self.update_idletasks()
        key = self._difficulty_key()
        self.controller.new_game(key)
        self.configure(cursor="")
        btn = self.action_buttons.get("note")
        if btn:
            btn.configure(
                fg_color=self.theme["button_bg"],
                text_color=self.theme["button_text"],
            )
        self.focus_set()
        self._refresh()

    # ── Refresh ─────────────────────────────────────────────

    def _refresh(self):
        self.grid_widget.draw()
        self._update_status()
        self._update_numpad()

    def _update_status(self):
        t = self.t
        self.timer_label.configure(
            text=f"\u23f1  {self.controller.format_time()}"
        )
        errors = self.controller.errors
        e_color = (
            self.theme["error_color"]
            if errors > 0
            else self.theme["status_text"]
        )
        self.error_label.configure(
            text=f"\u274c  {t['errors_label']}: {errors}/{MAX_ERRORS}",
            text_color=e_color,
        )
        self.hint_label.configure(
            text=f"\U0001f4a1  {t['hint_label']}: "
                 f"{self.controller.hints_remaining}"
        )
        hint_btn = self.action_buttons.get("hint")
        if hint_btn:
            hint_btn.configure(
                text=f'{t["hint"]} ({self.controller.hints_remaining})'
            )

    def _update_numpad(self):
        board = self.controller.board
        selected = self.controller.selected_cell
        sel_val = board.get_value(*selected) if selected else 0

        for i, btn in enumerate(self.numpad_buttons):
            num = i + 1
            count = board.get_number_count(num)
            if count >= 9:
                btn.configure(
                    fg_color=self.theme["numpad_complete"],
                    text_color=self.theme["grid_thin"],
                )
            elif sel_val == num and sel_val != 0:
                btn.configure(
                    fg_color=self.theme["accent"],
                    text_color="#1E1E2E",
                )
            else:
                btn.configure(
                    fg_color=self.theme["button_bg"],
                    text_color=self.theme["button_text"],
                )

    def _tick_timer(self):
        if not self.controller.game_over and not self.controller.game_won:
            self.timer_label.configure(
                text=f"\u23f1  {self.controller.format_time()}"
            )
        self.after(1000, self._tick_timer)

    # ── Language toggle ─────────────────────────────────────

    def _toggle_language(self):
        old_key = self._difficulty_key()
        self.lang = "en" if self.lang == "tr" else "tr"
        self.t = TRANSLATIONS[self.lang]
        self.lang_btn.configure(text=self.lang.upper())

        self._build_difficulty_maps()
        self.difficulty_menu.configure(
            values=list(self._diff_display.values())
        )
        self.difficulty_var.set(self._difficulty_display(old_key))

        self._update_all_texts()

    def _update_all_texts(self):
        t = self.t
        self.new_game_btn.configure(text=t["new_game"])
        self.action_buttons["undo"].configure(text=t["undo"])
        self.action_buttons["hint"].configure(
            text=f'{t["hint"]} ({self.controller.hints_remaining})'
        )
        self.action_buttons["note"].configure(text=t["note"])
        self.action_buttons["autonote"].configure(text=t["auto_note"])
        self.action_buttons["solve"].configure(text=t["solve"])
        self._update_status()

    # ── Theme toggle ────────────────────────────────────────

    def _toggle_theme(self):
        if self.theme_name == "dark":
            self.theme_name = "light"
            self.theme = LIGHT_THEME
            ctk.set_appearance_mode("light")
            self.theme_btn.configure(text="\U0001f319")
        else:
            self.theme_name = "dark"
            self.theme = DARK_THEME
            ctk.set_appearance_mode("dark")
            self.theme_btn.configure(text="\u2600")
        self._apply_theme()

    def _apply_theme(self):
        t = self.theme
        self.configure(fg_color=t["bg"])
        self.toolbar.configure(fg_color=t["frame_bg"])
        self.title_label.configure(text_color=t["accent"])
        self.theme_btn.configure(
            fg_color=t["button_bg"],
            hover_color=t["button_hover"],
            text_color=t["button_text"],
        )
        self.lang_btn.configure(
            fg_color=t["button_bg"],
            hover_color=t["button_hover"],
            text_color=t["accent"],
        )
        self.new_game_btn.configure(
            fg_color=t["accent"], hover_color=t["accent_hover"]
        )
        self.difficulty_menu.configure(
            fg_color=t["button_bg"],
            button_color=t["button_hover"],
            button_hover_color=t["button_active"],
            dropdown_fg_color=t["cell_bg"],
            dropdown_hover_color=t["button_hover"],
            dropdown_text_color=t["button_text"],
            text_color=t["button_text"],
        )
        self.grid_frame.configure(fg_color=t["bg"])
        self.grid_widget.set_theme(self.theme_name)
        self.numpad_frame.configure(fg_color=t["bg"])
        self.action_frame.configure(fg_color=t["bg"])

        for btn in self.numpad_buttons:
            btn.configure(
                fg_color=t["button_bg"],
                hover_color=t["button_hover"],
                text_color=t["button_text"],
            )

        for key, btn in self.action_buttons.items():
            if key == "note" and self.controller.note_mode:
                btn.configure(
                    fg_color=t["accent"],
                    text_color="#1E1E2E",
                    hover_color=t["accent_hover"],
                )
            else:
                btn.configure(
                    fg_color=t["button_bg"],
                    hover_color=t["button_hover"],
                    text_color=t["button_text"],
                )

        self.status_frame.configure(fg_color=t["frame_bg"])
        self.timer_label.configure(text_color=t["status_text"])
        self.error_label.configure(text_color=t["status_text"])
        self.hint_label.configure(text_color=t["status_text"])
        self._refresh()

    # ── Dialogs ─────────────────────────────────────────────

    def _show_game_over(self):
        t = self.t
        dialog = ctk.CTkToplevel(self)
        dialog.title(t["game_over_title"])
        dialog.geometry("320x230")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=self.theme["bg"])

        ctk.CTkLabel(
            dialog, text="\U0001f480", font=(FONT_FAMILY, 48)
        ).pack(pady=(25, 5))
        ctk.CTkLabel(
            dialog, text=t["game_over_heading"],
            font=(FONT_FAMILY, 22, "bold"),
            text_color=self.theme["error_color"],
        ).pack(pady=5)
        ctk.CTkLabel(
            dialog,
            text=f'{t["game_over_msg"]}\n'
                 f'{t["time_label"]}: {self.controller.format_time()}',
            font=(FONT_FAMILY, 13),
            text_color=self.theme["status_text"],
        ).pack(pady=5)
        ctk.CTkButton(
            dialog, text=t["new_game"],
            font=(FONT_FAMILY, 14, "bold"),
            fg_color=self.theme["accent"],
            hover_color=self.theme["accent_hover"],
            text_color="#1E1E2E", corner_radius=10,
            command=lambda: (dialog.destroy(), self._on_new_game()),
        ).pack(pady=15)

    def _show_win(self):
        t = self.t
        diff_display = self._difficulty_display(self.controller.difficulty)
        dialog = ctk.CTkToplevel(self)
        dialog.title(t["win_title"])
        dialog.geometry("340x260")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(fg_color=self.theme["bg"])

        ctk.CTkLabel(
            dialog, text="\U0001f389", font=(FONT_FAMILY, 48)
        ).pack(pady=(25, 5))
        ctk.CTkLabel(
            dialog, text=t["win_heading"],
            font=(FONT_FAMILY, 22, "bold"),
            text_color=self.theme["success_color"],
        ).pack(pady=5)
        ctk.CTkLabel(
            dialog,
            text=(
                f'{t["win_msg"]}\n'
                f'{t["difficulty_label"]}: {diff_display}\n'
                f'{t["time_label"]}: {self.controller.format_time()}  |  '
                f'{t["errors_label"]}: {self.controller.errors}'
            ),
            font=(FONT_FAMILY, 13),
            text_color=self.theme["status_text"],
        ).pack(pady=5)
        ctk.CTkButton(
            dialog, text=t["new_game"],
            font=(FONT_FAMILY, 14, "bold"),
            fg_color=self.theme["accent"],
            hover_color=self.theme["accent_hover"],
            text_color="#1E1E2E", corner_radius=10,
            command=lambda: (dialog.destroy(), self._on_new_game()),
        ).pack(pady=15)
