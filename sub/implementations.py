from __init__.base import AchievementBase

class StoryAchievement(AchievementBase):
    def __init__(self, achievement_id, player_id, game_id, points, chapter):
        super().__init__(achievement_id, player_id, game_id, points)
        self.chapter = chapter

        @property
        def chapter(self):
            pass

        @chapter.setter
        def chapter(self,value):
            pass