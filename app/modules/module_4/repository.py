from .exceptions import AchievementNotFoundError, DuplicateAchievementError

class AchievementRepository:

    def __init__(self):
        self._items = {}

    def add(self, achievement):
        if achievement.achievement_id in self._items:
            raise DuplicateAchievementError("Bu basarim zaten kayitli.")
        self._items[achievement.achievement_id] = achievement

    def remove(self, achievement_id):
        self.find_by_id(achievement_id)  
        del self._items[achievement_id]


    def find_by_id(self, achievement_id):

        if achievement_id not in self._items:
            raise AchievementNotFoundError("Boyle bir basarim yok.")
        return self._items[achievement_id]


    def filter_by_player(self, player_id):
        return [x for x in self._items.values() if x.player_id == player_id]

    def filter_by_game(self, game_id):
        return [x for x in self._items.values() if x.game_id == game_id]

    def get_all(self):
        return list(self._items.values())

    
