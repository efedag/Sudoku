import copy
from typing import Dict, List, Set, Tuple


class SudokuBoard:

    def __init__(self):
        self.puzzle: List[List[int]] = [[0] * 9 for _ in range(9)]
        self.current: List[List[int]] = [[0] * 9 for _ in range(9)]
        self.solution: List[List[int]] = [[0] * 9 for _ in range(9)]
        self.notes: Dict[Tuple[int, int], Set[int]] = {}

    def setup(self, solution: List[List[int]], puzzle: List[List[int]]):
        self.solution = copy.deepcopy(solution)
        self.puzzle = copy.deepcopy(puzzle)
        self.current = copy.deepcopy(puzzle)
        self.notes = {}

    def get_value(self, row: int, col: int) -> int:
        return self.current[row][col]

    def set_value(self, row: int, col: int, value: int) -> bool:
        if self.is_fixed(row, col):
            return False
        self.current[row][col] = value
        if value != 0:
            self.notes.pop((row, col), None)
        return True

    def is_fixed(self, row: int, col: int) -> bool:
        return self.puzzle[row][col] != 0

    def is_correct(self, row: int, col: int) -> bool:
        return self.current[row][col] == self.solution[row][col]

    def get_conflicts(self, row: int, col: int) -> List[Tuple[int, int]]:
        value = self.current[row][col]
        if value == 0:
            return []
        conflicts = []
        for c in range(9):
            if c != col and self.current[row][c] == value:
                conflicts.append((row, c))
        for r in range(9):
            if r != row and self.current[r][col] == value:
                conflicts.append((r, col))
        br, bc = 3 * (row // 3), 3 * (col // 3)
        for r in range(br, br + 3):
            for c in range(bc, bc + 3):
                if (r, c) != (row, col) and self.current[r][c] == value:
                    if (r, c) not in conflicts:
                        conflicts.append((r, c))
        return conflicts

    def is_valid_placement(self, row: int, col: int, num: int) -> bool:
        old = self.current[row][col]
        self.current[row][col] = 0
        valid = True
        if num in self.current[row]:
            valid = False
        if valid:
            for r in range(9):
                if self.current[r][col] == num:
                    valid = False
                    break
        if valid:
            br, bc = 3 * (row // 3), 3 * (col // 3)
            for r in range(br, br + 3):
                for c in range(bc, bc + 3):
                    if self.current[r][c] == num:
                        valid = False
                        break
                if not valid:
                    break
        self.current[row][col] = old
        return valid

    def is_complete(self) -> bool:
        return all(
            self.current[r][c] == self.solution[r][c]
            for r in range(9)
            for c in range(9)
        )

    def toggle_note(self, row: int, col: int, num: int):
        if self.is_fixed(row, col) or self.current[row][col] != 0:
            return
        key = (row, col)
        if key not in self.notes:
            self.notes[key] = set()
        self.notes[key].symmetric_difference_update({num})
        if not self.notes[key]:
            del self.notes[key]

    def get_notes(self, row: int, col: int) -> Set[int]:
        return self.notes.get((row, col), set())

    def auto_fill_notes(self):
        for r in range(9):
            for c in range(9):
                if self.current[r][c] == 0:
                    candidates = {
                        n
                        for n in range(1, 10)
                        if self.is_valid_placement(r, c, n)
                    }
                    if candidates:
                        self.notes[(r, c)] = candidates
                    else:
                        self.notes.pop((r, c), None)

    def get_number_count(self, num: int) -> int:
        count = 0
        for r in range(9):
            for c in range(9):
                if self.current[r][c] == num:
                    count += 1
        return count
