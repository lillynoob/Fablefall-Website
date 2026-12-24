from abc import ABC, abstractmethod

class StartTurnAbility(ABC):

    @abstractmethod
    def on_start_turn(self, board_manager, owner):
        pass