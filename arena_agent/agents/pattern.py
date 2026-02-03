from .base import ExternalAgent

class AgentPattern(ExternalAgent):
    """
    Agent that follows a predictable pattern.
    """
    def __init__(self, agent_id: str, address: str):
        super().__init__(agent_id, address)
        self.counter = 0

    def get_move(self, game_state: dict) -> any:
        if 'moves' in game_state: # Rock-Paper-Scissors
            moves = ['rock', 'paper', 'scissors']
            move = moves[self.counter % 3]
            self.counter += 1
            return move
        elif 'board' in game_state: # Tic-Tac-Toe
            # Just take the first available slot
            available_moves = [i for i, x in enumerate(game_state['board']) if x is None]
            return available_moves[0] if available_moves else None
        return None
