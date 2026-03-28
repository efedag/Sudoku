import json
import os
import random
import time
from typing import Any, Dict, List, Optional, Set, Tuple

from models.board import SudokuBoard
from models.generator import SudokuGenerator
from utils.constants import MAX_ERRORS, MAX_HINTS


class UndoAction:
    def __init__(
        self,
        row: int,
        col: int,
        old_value: int,
        new_value: int,
        old_notes: Optional[Set[int]] = None,
        affected_notes: Optional[Dict[Tuple[int, int], Set[int]]] = None,
    ):
        self.row = row
        self.col = col
        self.old_value = old_value
        self.new_value = new_value
        self.old_notes = old_notes.copy() if old_notes else set()
        self.affected_notes = (
            {k: v.copy() for k, v in affected_notes.items()}
            if affected_notes
            else {}
        )


class GameController:

    def __init__(self):
        self.board = SudokuBoard()
        self.generator = SudokuGenerator()
        self.selected_cell: Optional[Tuple[int, int]] = None
        self.errors = 0
        self.hints_remaining = MAX_HINTS
        self.note_mode = False
        self.undo_stack: List[UndoAction] = []
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.game_over = False
        self.game_won = False
        self.difficulty = "easy"
        self.conflict_cells: List[Tuple[int, int]] = []

    def new_game(self, difficulty: str = "easy"):
        self.difficulty = difficulty
        solution, puzzle = self.generator.generate(difficulty)
        self.board.setup(solution, puzzle)
        self.selected_cell = None
        self.errors = 0
        self.hints_remaining = MAX_HINTS
        self.note_mode = False
        self.undo_stack = []
        self.start_time = time.time()
        self.end_time = None
        self.game_over = False
        self.game_won = False
        self.conflict_cells = []

    def select_cell(self, row: int, col: int):
        if self.game_over or self.game_won:
            return
        if self.selected_cell == (row, col):
            self.selected_cell = None
        else:
            self.selected_cell = (row, col)
        self.conflict_cells = []

    def input_number(self, num: int) -> Dict[str, Any]:
        result = {
            "action": None,
            "valid": True,
            "error": False,
            "complete": False,
            "game_over": False,
            "row": -1,
            "col": -1,
        }

        if not self.selected_cell or self.game_over or self.game_won:
            return result

        row, col = self.selected_cell
        result["row"] = row
        result["col"] = col

        if self.board.is_fixed(row, col):
            return result

        if self.note_mode:
            if self.board.get_value(row, col) != 0:
                return result
            old_notes = self.board.get_notes(row, col).copy()
            self.board.toggle_note(row, col, num)
            action = UndoAction(row, col, 0, 0, old_notes)
            self.undo_stack.append(action)
            result["action"] = "note"
            return result

        old_value = self.board.get_value(row, col)
        old_notes = self.board.get_notes(row, col).copy()
        is_correct = num == self.board.solution[row][col]

        self.board.set_value(row, col, num)

        if not is_correct:
            self.errors += 1
            self.conflict_cells = self.board.get_conflicts(row, col)
            self.conflict_cells.append((row, col))
            action = UndoAction(row, col, old_value, num, old_notes)
            self.undo_stack.append(action)
            result["error"] = True
            result["valid"] = False
            if self.errors >= MAX_ERRORS:
                self.game_over = True
                self.end_time = time.time()
                result["game_over"] = True
        else:
            self.conflict_cells = []
            affected = self._remove_related_notes(row, col, num)
            action = UndoAction(row, col, old_value, num, old_notes, affected)
            self.undo_stack.append(action)
            result["action"] = "place"
            if self.board.is_complete():
                self.game_won = True
                self.end_time = time.time()
                result["complete"] = True
                self._save_high_score()

        return result

    def delete_number(self):
        if not self.selected_cell or self.game_over or self.game_won:
            return

        row, col = self.selected_cell
        if self.board.is_fixed(row, col):
            return

        old_value = self.board.get_value(row, col)

        if old_value == 0:
            old_notes = self.board.get_notes(row, col).copy()
            if old_notes:
                self.board.notes.pop((row, col), None)
                action = UndoAction(row, col, 0, 0, old_notes)
                self.undo_stack.append(action)
            return

        old_notes = self.board.get_notes(row, col).copy()
        action = UndoAction(row, col, old_value, 0, old_notes)
        self.undo_stack.append(action)
        self.board.set_value(row, col, 0)
        self.conflict_cells = []

    def undo(self):
        if not self.undo_stack or self.game_over or self.game_won:
            return

        action = self.undo_stack.pop()
        self.board.current[action.row][action.col] = action.old_value

        if action.old_notes:
            self.board.notes[(action.row, action.col)] = action.old_notes.copy()
        else:
            self.board.notes.pop((action.row, action.col), None)

        for key, notes in action.affected_notes.items():
            if key not in self.board.notes:
                self.board.notes[key] = set()
            self.board.notes[key] |= notes

        self.selected_cell = (action.row, action.col)
        self.conflict_cells = []

    def use_hint(self) -> Optional[Tuple[int, int, int]]:
        if self.hints_remaining <= 0 or self.game_over or self.game_won:
            return None

        empty_cells = [
            (r, c)
            for r in range(9)
            for c in range(9)
            if self.board.current[r][c] != self.board.solution[r][c]
        ]
        if not empty_cells:
            return None

        row, col = random.choice(empty_cells)
        correct = self.board.solution[row][col]
        old_value = self.board.get_value(row, col)
        old_notes = self.board.get_notes(row, col).copy()

        self.board.set_value(row, col, correct)
        self.hints_remaining -= 1
        affected = self._remove_related_notes(row, col, correct)
        action = UndoAction(row, col, old_value, correct, old_notes, affected)
        self.undo_stack.append(action)
        self.selected_cell = (row, col)
        self.conflict_cells = []

        if self.board.is_complete():
            self.game_won = True
            self.end_time = time.time()
            self._save_high_score()

        return (row, col, correct)

    def toggle_note_mode(self) -> bool:
        self.note_mode = not self.note_mode
        return self.note_mode

    def auto_notes(self):
        if self.game_over or self.game_won:
            return
        self.board.auto_fill_notes()

    def solve_puzzle(self):
        if self.game_over:
            return
        for r in range(9):
            for c in range(9):
                self.board.current[r][c] = self.board.solution[r][c]
        self.board.notes.clear()
        self.game_won = True
        self.end_time = time.time()

    def get_elapsed_time(self) -> float:
        if self.start_time is None:
            return 0.0
        if self.end_time is not None:
            return self.end_time - self.start_time
        return time.time() - self.start_time

    def format_time(self) -> str:
        total = int(self.get_elapsed_time())
        return f"{total // 60:02d}:{total % 60:02d}"

    def _remove_related_notes(
        self, row: int, col: int, num: int
    ) -> Dict[Tuple[int, int], Set[int]]:
        removed: Dict[Tuple[int, int], Set[int]] = {}

        coords = set()
        for c in range(9):
            coords.add((row, c))
        for r in range(9):
            coords.add((r, col))
        br, bc = 3 * (row // 3), 3 * (col // 3)
        for r in range(br, br + 3):
            for c in range(bc, bc + 3):
                coords.add((r, c))

        for key in coords:
            notes = self.board.notes.get(key)
            if notes and num in notes:
                removed[key] = {num}
                notes.discard(num)
                if not notes:
                    del self.board.notes[key]

        return removed

    def _get_scores_path(self) -> str:
        return os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "highscores.json",
        )

    def _save_high_score(self):
        path = self._get_scores_path()
        scores: Dict[str, list] = {}
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    scores = json.load(f)
            except (json.JSONDecodeError, IOError):
                scores = {}
        if self.difficulty not in scores:
            scores[self.difficulty] = []
        scores[self.difficulty].append(round(self.get_elapsed_time(), 1))
        scores[self.difficulty].sort()
        scores[self.difficulty] = scores[self.difficulty][:10]
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(scores, f, indent=2, ensure_ascii=False)
        except IOError:
            pass

    def get_high_scores(self) -> Dict[str, List[float]]:
        path = self._get_scores_path()
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {}
