import random
from .base import ExternalAgent

class AgentRandom(ExternalAgent):
    """
    Agent that makes random valid moves.
    """
    def get_move(self, game_state: dict) -> any:
        if 'moves' in game_state: # Rock-Paper-Scissors
            return random.choice(['rock', 'paper', 'scissors'])
        elif 'board' in game_state: # Tic-Tac-Toe
            available_moves = [i for i, x in enumerate(game_state['board']) if x is None]
            return random.choice(available_moves) if available_moves else None
        return None
