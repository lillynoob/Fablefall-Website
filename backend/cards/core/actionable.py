
from abc import ABC, abstractmethod


class Actionable(ABC):

    @abstractmethod
    def actionable(self, board):
        pass
