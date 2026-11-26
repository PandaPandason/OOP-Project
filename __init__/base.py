from abc import ABC, abstractmethod
from enum import Enum

class AchievementStatus(Enum):
    LOCKED = "locked"
    IN_PROGRESS = "in_progress"
    UNLOCKED = "unlocked"
    REVOKED = "revoked"

class AchievementBase(ABC):
    def __init__(self , status, points, game_id, player_id,achievement_id):
        self.achievement_id = achievement_id
        self.player_id = player_id
        self.game_id = game_id
        self.points = points
        self._status = AchievementStatus.LOCKED

        @property
        def points(self):
            return self._points

        @points.setter
        @def points(self,value):
            if:
        

            self._status = value
            pass
