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


class SocialAchievement(AchievementBase):
    FRIENDS_BONUS = 5

    def __init__(self, achievement_id, player_id, game_id, points,required_friends):
        super().__init__(achievement_id, player_id, game_id, points)
        self.required_friends = required_friends

    @property
    def required_friends(self):
        return self._required_friends

    @required_friends.setter
    def required_friends(self,value):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("friends degeri tam sayi olmalidir.  ")
        if value < 0:
            raise ValueError("friends degeri negatif olamaz.")

        self._required_friends = value

    def calculate_rewards(self):
        return self.points + self.required_friends * self.FRIENDS_BONUS

    def check_unlock_condition(self, progress):
        return progress >= self.required_friends



class SkillAchievement(AchievementBase):
    SKILL_MULTIPLIER = 1.5

    def __init__(self, achievement_id, player_id, game_id, points,targeted_score):
        super().__init__(achievement_id, player_id, game_id, points)
        self.targeted_score = targeted_score

    @property
    def targeted_score(self):
        return self._targeted_score

    @targeted_score.setter
    def targeted_score(self,value):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError("score sayi olmalidir.")
        if value <= 0:
            raise ValueError("score degeri 0 ya da negatif olamaz.")

        self._targeted_score = value

    def calculate_rewards(self):
        return int(self.points  * self.SKILL_MULTIPLIER)

    def check_unlock_condition(self, progress):
        return progress >= self.targeted_score
