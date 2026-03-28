import copy
from typing import List, Optional, Tuple


class SudokuSolver:

    @staticmethod
    def is_valid(board: List[List[int]], row: int, col: int, num: int) -> bool:
        if num in board[row]:
            return False
        for r in range(9):
            if board[r][col] == num:
                return False
        br, bc = 3 * (row // 3), 3 * (col // 3)
        for r in range(br, br + 3):
            for c in range(bc, bc + 3):
                if board[r][c] == num:
                    return False
        return True

    @staticmethod
    def find_empty_mrv(board: List[List[int]]) -> Optional[Tuple[int, int]]:
        """Find empty cell with fewest valid candidates (MRV heuristic)."""
        min_options = 10
        best = None
        for r in range(9):
            for c in range(9):
                if board[r][c] == 0:
                    options = sum(
                        1 for n in range(1, 10)
                        if SudokuSolver.is_valid(board, r, c, n)
                    )
                    if options == 0:
                        return (r, c)
                    if options < min_options:
                        min_options = options
                        best = (r, c)
                        if options == 1:
                            return best
        return best

    def solve(self, board: List[List[int]]) -> bool:
        cell = self.find_empty_mrv(board)
        if cell is None:
            return True
        row, col = cell
        for num in range(1, 10):
            if self.is_valid(board, row, col, num):
                board[row][col] = num
                if self.solve(board):
                    return True
                board[row][col] = 0
        return False

    def count_solutions(self, board: List[List[int]], limit: int = 2) -> int:
        board_copy = copy.deepcopy(board)
        self._sol_count = 0
        self._sol_limit = limit
        self._count_helper(board_copy)
        return self._sol_count

    def _count_helper(self, board: List[List[int]]):
        if self._sol_count >= self._sol_limit:
            return
        cell = self.find_empty_mrv(board)
        if cell is None:
            self._sol_count += 1
            return
        row, col = cell
        for num in range(1, 10):
            if self.is_valid(board, row, col, num):
                board[row][col] = num
                self._count_helper(board)
                if self._sol_count >= self._sol_limit:
                    board[row][col] = 0
                    return
                board[row][col] = 0
