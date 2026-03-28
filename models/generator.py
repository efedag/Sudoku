import copy
import random
from typing import List, Tuple

from models.solver import SudokuSolver


class SudokuGenerator:

    def __init__(self):
        self.solver = SudokuSolver()

    def generate(self, difficulty: str) -> Tuple[List[List[int]], List[List[int]]]:
        from utils.constants import DIFFICULTIES

        for _ in range(20):
            board = [[0] * 9 for _ in range(9)]
            if self._fill_board(board):
                solution = copy.deepcopy(board)
                min_filled, max_filled = DIFFICULTIES[difficulty]
                target = random.randint(min_filled, max_filled)
                puzzle = self._remove_cells(
                    copy.deepcopy(board), 81 - target
                )
                return solution, puzzle

        raise RuntimeError("Puzzle oluşturulamadı")

    def _fill_board(self, board: List[List[int]]) -> bool:
        self._fill_diagonal_boxes(board)
        return self._solve_random(board)

    def _fill_diagonal_boxes(self, board: List[List[int]]):
        for box in range(0, 9, 3):
            nums = list(range(1, 10))
            random.shuffle(nums)
            idx = 0
            for r in range(box, box + 3):
                for c in range(box, box + 3):
                    board[r][c] = nums[idx]
                    idx += 1

    def _solve_random(self, board: List[List[int]]) -> bool:
        cell = SudokuSolver.find_empty_mrv(board)
        if cell is None:
            return True
        row, col = cell
        nums = list(range(1, 10))
        random.shuffle(nums)
        for num in nums:
            if SudokuSolver.is_valid(board, row, col, num):
                board[row][col] = num
                if self._solve_random(board):
                    return True
                board[row][col] = 0
        return False

    def _remove_cells(
        self, board: List[List[int]], count: int
    ) -> List[List[int]]:
        cells = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(cells)
        removed = 0

        for row, col in cells:
            if removed >= count:
                break
            val = board[row][col]
            if val == 0:
                continue
            board[row][col] = 0
            if self.solver.count_solutions(board, 2) != 1:
                board[row][col] = val
            else:
                removed += 1

        return board
