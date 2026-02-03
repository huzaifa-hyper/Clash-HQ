from abc import ABC, abstractmethod

class ExternalAgent(ABC):
    """
    Base class for all external agents participating in the Arena.
    """
    def __init__(self, agent_id: str, address: str):
        self.agent_id = agent_id
        self.address = address

    @abstractmethod
    def get_move(self, game_state: dict) -> any:
        """Decide next move based on the current game state."""
        pass
