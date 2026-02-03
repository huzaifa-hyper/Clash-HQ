from abc import ABC, abstractmethod

class GameInterface(ABC):
    """
    Base interface for all games in the Arena.
    """
    @abstractmethod
    def make_move(self, agent_id: str, move: any):
        """Register a move for a given agent."""
        pass

    @abstractmethod
    def is_finished(self) -> bool:
        """Return True if the game is over."""
        pass

    @abstractmethod
    def get_winner(self) -> str:
        """Return the agent_id of the winner, or None if it's a draw."""
        pass

    @abstractmethod
    def get_state(self) -> dict:
        """Return the current state of the game."""
        pass
