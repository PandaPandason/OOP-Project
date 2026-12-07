from .base import AchievementBase, AchievementStatus
from .exceptions import AchievementError, FriendError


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
        if value < 1:
            raise ValueError("friends degeri 1'den kucuk olamaz.")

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

# Acilana kadar basligi gizli kalan basarim
class HiddenAchievement(AchievementBase):
    HIDDEN_MULTIPLIER = 3
    HIDDEN_TITLE = "???"

    # Ortak alanlari base'e gonderir, gizli hedefi ekler
    def __init__(self, achievement_id, player_id, game_id, points, title, secret_target):
        super().__init__(achievement_id, player_id, game_id, points, title)
        self.secret_target = secret_target

    # Gizli hedef degerini dondurur
    @property
    def secret_target(self):
        return self._secret_target

    # Gizli hedefin pozitif bir sayi olmasini zorunlu kilar
    @secret_target.setter
    def secret_target(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError("secret_target sayi olmalidir.")
        if value <= 0:
            raise ValueError("secret_target 0 ya da negatif olamaz.")
        self._secret_target = value

    # Puani gizli carpanla carpip tam sayi dondurur
    def calculate_rewards(self):
        return int(self.points * self.HIDDEN_MULTIPLIER)

    # Ilerleme gizli hedefe ulasti mi kontrol eder
    def check_unlock_condition(self, progress):
        return progress >= self.secret_target

    # Basarim acilana kadar gercek baslik yerine gizli baslik dondurur
    def get_display_title(self):
        if self.status == AchievementStatus.UNLOCKED:
            return self.title
        return self.HIDDEN_TITLE


class AchievementService:

    def __init__(self, repository):
        self._repository = repository

    def define_achievement(self, achievement):
        self._repository.add(achievement)
        return achievement

    # Koşul sağlanıyorsa başarımı açar, sağlanmıyorsa hata fırlatır
    def unlock_achievement(self, achievement_id, progress):
        achievement = self._repository.find_by_id(achievement_id)
        if not achievement.check_unlock_condition(progress):
            raise AchievementError("Acilma kosulu saglanmadi.")
        achievement.unlock()
        return achievement


    def revoke_achievement(self, achievement_id):
        achievement = self._repository.find_by_id(achievement_id)
        achievement.revoke()
        return achievement

    def calculate_total_points(self, player_id):
        achievements = self._repository.filter_by_player(player_id)
        return sum(a.points for a in achievements if a.status == AchievementStatus.UNLOCKED)

    def update_progress(self, player_id, game_id, progress):
        if progress < 0:
            raise ValueError("Ilerleme negatif olamaz.")
        achievements = self._repository.filter_by_player(player_id)
        game_achievements = [a for a in achievements if a.game_id == game_id]
        newly_unlocked = []

        for a in game_achievements:
            if a.status in (AchievementStatus.UNLOCKED, AchievementStatus.REVOKED):
                continue
            if a.check_unlock_condition(progress):
                a.unlock()
                newly_unlocked.append(a)
            elif progress > 0:
                a.status = AchievementStatus.IN_PROGRESS
        return newly_unlocked
    

class SocialService:
    def __init__(self):
        self._friends = {}

    def add_friend(self,player_id,friend_id):
        if player_id == friend_id:
            raise FriendError("Kendini arkadas ekleyemezsin.")

        if friend_id in self._friends.get(player_id, set()):
            raise FriendError("Eklemeye calistiginiz kullanici ile hali hazirda arkadassiniz.")
            
        if player_id not in self._friends:
            self._friends[player_id] = set()
        if friend_id not in self._friends:
            self._friends[friend_id] = set()
        self._friends[player_id].add(friend_id)
        self._friends[friend_id].add(player_id)

    def remove_friend(self,player_id,friend_id):
        if not friend_id in self._friends.get(player_id, set()):
            raise FriendError("Bu kullanici ile hali hazirda arkadas degilsiniz.")
        self._friends[player_id].remove(friend_id)
        self._friends[friend_id].remove(player_id)

    def get_friends(self,player_id):
        return list(self._friends.get(player_id, set()))

class LeaderboardService:
    def __init__(self, achievement_service, repository):
        self._achievement_service = achievement_service
        self._repository = repository

    def get_leaderboard(self, limit = None):
        player_ids = set()
        for a in self._repository.get_all():
            player_ids.add(a.player_id)

        leaderboard = []
        for id in player_ids:
            leaderboard.append((id, self._achievement_service.calculate_total_points(id)))
            
        leaderboard = sorted(leaderboard, key=lambda pair: pair[1], reverse=True)
        return leaderboard[:limit]
