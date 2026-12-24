from abc import ABC, abstractmethod

class DyingCard(ABC):

    @abstractmethod
    def on_death(self, board_manager, owner):
        pass