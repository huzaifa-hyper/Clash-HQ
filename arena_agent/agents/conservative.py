from .base import ExternalAgent

class AgentConservative(ExternalAgent):
    """
    Agent that plays conservatively (prefers known safe moves).
    """
    def get_move(self, game_state: dict) -> any:
        if 'moves' in game_state: # Rock-Paper-Scissors
            # Conservative might always pick rock, or some other fixed choice
            return 'rock'
        elif 'board' in game_state: # Tic-Tac-Toe
            # Prefers center, then corners, then edges
            board = game_state['board']
            if board[4] is None:
                return 4
            for i in [0, 2, 6, 8]:
                if board[i] is None:
                    return i
            for i in [1, 3, 5, 7]:
                if board[i] is None:
                    return i
        return None
