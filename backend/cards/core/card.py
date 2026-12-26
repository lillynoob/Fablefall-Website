from abc import ABC, abstractmethod
import uuid

class Card(ABC):

    def __init__(
        self,
        ink_cost,
        hp,
        atk,
        direction,
        sprite="NO-IMG-PATH",
        groups=None,
        description="NO-DESC"
    ):
    
        self.ink_cost = ink_cost
        self.description = description

        self.max_hp = hp
        self.hp = hp
        self.atk = atk

        self.direction = direction
        self.resting = False
        self.sprite = sprite

        self.groups = groups or []
        self.id = str(uuid.uuid4())

    @property
    @abstractmethod
    def name(self):
        pass

    def has_group(self, group):
        return group in self.groups