from .base import AchievementBase

class StoryAchievement(AchievementBase):
    CHAPTER_BONUS = 10

    def __init__(self, achievement_id, player_id, game_id, points, chapter):
        super().__init__(achievement_id, player_id, game_id, points)
        self.chapter = chapter

    
    
    @property
    def chapter(self):
        return self._chapter

        
    @chapter.setter
    def chapter(self,value):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("Chapter tam sayi olmalidir.  ")
        if value < 1:
            raise ValueError("Chapter 0 ya da negatif olamaz.")
                    
        self._chapter = value    

    def calculate_rewards(self):
        return self.points + self.chapter * self.CHAPTER_BONUS 


    def check_unlock_condition(self, progress):
        return progress >= self.chapter


# for a in [story, skill, social]:
#   print(a.calculate_rewards())