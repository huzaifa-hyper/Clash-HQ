from .base import GameInterface

class TicTacToe(GameInterface):
    """
    Tic-Tac-Toe implementation.
    Multi-round game where agents take turns.
    """
    def __init__(self, agent_a_id: str, agent_b_id: str):
        self.agents = [agent_a_id, agent_b_id]
        self.board = [None] * 9
        self.winner = None
        self.finished = False
        self.current_turn_index = 0

    def make_move(self, agent_id: str, move: int):
        if self.finished:
            raise ValueError("Game already finished")
        if agent_id != self.agents[self.current_turn_index]:
            raise ValueError("Not this agent's turn")
        if not (0 <= move <= 8) or self.board[move] is not None:
            raise ValueError("Invalid move")

        self.board[move] = agent_id

        if self._check_winner():
            self.winner = agent_id
            self.finished = True
        elif all(x is not None for x in self.board):
            self.winner = None # Draw
            self.finished = True
        else:
            self.current_turn_index = 1 - self.current_turn_index

    def _check_winner(self) -> bool:
        lines = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8], # rows
            [0, 3, 6], [1, 4, 7], [2, 5, 8], # cols
            [0, 4, 8], [2, 4, 6]             # diags
        ]
        for line in lines:
            if self.board[line[0]] and \
               self.board[line[0]] == self.board[line[1]] == self.board[line[2]]:
                return True
        return False

    def is_finished(self) -> bool:
        return self.finished

    def get_winner(self) -> str:
        return self.winner

    def get_state(self) -> dict:
        return {
            "board": self.board,
            "turn": self.agents[self.current_turn_index],
            "finished": self.finished,
            "winner": self.winner
        }
