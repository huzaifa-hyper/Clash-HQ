from .base import GameInterface

class RockPaperScissors(GameInterface):
    """
    Rock-Paper-Scissors implementation.
    Single-round game where both agents submit moves simultaneously.
    """
    def __init__(self, agent_a_id: str, agent_b_id: str):
        self.agents = [agent_a_id, agent_b_id]
        self.moves = {}
        self.winner = None
        self.finished = False

    def make_move(self, agent_id: str, move: str):
        if agent_id not in self.agents:
            raise ValueError("Agent not in this match")
        if move not in ['rock', 'paper', 'scissors']:
            raise ValueError("Invalid move")

        self.moves[agent_id] = move

        if len(self.moves) == 2:
            self._resolve_winner()

    def _resolve_winner(self):
        m1 = self.moves[self.agents[0]]
        m2 = self.moves[self.agents[1]]

        if m1 == m2:
            self.winner = None # Draw
        elif (m1 == 'rock' and m2 == 'scissors') or \
             (m1 == 'paper' and m2 == 'rock') or \
             (m1 == 'scissors' and m2 == 'paper'):
            self.winner = self.agents[0]
        else:
            self.winner = self.agents[1]

        self.finished = True

    def is_finished(self) -> bool:
        return self.finished

    def get_winner(self) -> str:
        return self.winner

    def get_state(self) -> dict:
        return {
            "moves": self.moves,
            "finished": self.finished,
            "winner": self.winner
        }
