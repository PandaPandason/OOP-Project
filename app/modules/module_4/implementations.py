from .base import AchievementBase, AchievementStatus
from .exceptions import AchievementError, FriendError


# Hikaye bolumu tamamlamaya bagli basarim sinifi
class StoryAchievement(AchievementBase):
    CHAPTER_BONUS = 10

    # Ortak alanlari taban sinifa iletir ve hedef bolumu atar
    def __init__(self, achievement_id, player_id, game_id, points, chapter, title="Isimsiz basarim"):
        super().__init__(achievement_id, player_id, game_id, points, title)
        self.chapter = chapter

    # Hedef bolum numarasini dondurur
    @property
    def chapter(self):
        return self._chapter

    # Bolum numarasinin 1 veya daha buyuk tam sayi olmasini dogrular
    @chapter.setter
    def chapter(self, value):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("Chapter tam sayi olmalidir.  ")
        if value < 1:
            raise ValueError("Chapter 0 ya da negatif olamaz.")
        self._chapter = value

    # Taban puana bolum bonusu ekleyerek odulu hesaplar
    def calculate_rewards(self):
        return self.points + self.chapter * self.CHAPTER_BONUS

    # Ilerlemenin hedef bolume ulasip ulasmadigini kontrol eder
    def check_unlock_condition(self, progress):
        return progress >= self.chapter

    # Hikaye basarimini bolum bilgisiyle birlikte sozluge cevirir
    def to_dict(self):
        data = super().to_dict()
        data["chapter"] = self.chapter
        return data


# Arkadas sayisina bagli sosyal basarim sinifi
class SocialAchievement(AchievementBase):
    FRIENDS_BONUS = 5

    # Ortak alanlari taban sinifa iletir ve gereken arkadas sayisini atar
    def __init__(self, achievement_id, player_id, game_id, points, required_friends, title="Isimsiz basarim"):
        super().__init__(achievement_id, player_id, game_id, points, title)
        self.required_friends = required_friends

    # Gereken arkadas sayisini dondurur
    @property
    def required_friends(self):
        return self._required_friends

    # Gereken arkadas sayisinin en az 1 tam sayi olmasini dogrular
    @required_friends.setter
    def required_friends(self, value):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("friends degeri tam sayi olmalidir.  ")
        if value < 1:
            raise ValueError("friends degeri 1'den kucuk olamaz.")
        self._required_friends = value

    # Taban puana arkadas bonusu ekleyerek odulu hesaplar
    def calculate_rewards(self):
        return self.points + self.required_friends * self.FRIENDS_BONUS

    # Arkadas sayisinin hedefe ulasip ulasmadigini kontrol eder
    def check_unlock_condition(self, progress):
        return progress >= self.required_friends

    # Sosyal basarimi arkadas hedefiyle birlikte sozluge cevirir
    def to_dict(self):
        data = super().to_dict()
        data["required_friends"] = self.required_friends
        return data


# Hedef skora ulasmaya bagli beceri basarimi sinifi
class SkillAchievement(AchievementBase):
    SKILL_MULTIPLIER = 1.5

    # Ortak alanlari taban sinifa iletir ve hedef skoru atar
    def __init__(self, achievement_id, player_id, game_id, points, targeted_score, title="Isimsiz basarim"):
        super().__init__(achievement_id, player_id, game_id, points, title)
        self.targeted_score = targeted_score

    # Hedef skoru dondurur
    @property
    def targeted_score(self):
        return self._targeted_score

    # Hedef skorun pozitif sayi olmasini dogrular
    @targeted_score.setter
    def targeted_score(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError("score sayi olmalidir.")
        if value <= 0:
            raise ValueError("score degeri 0 ya da negatif olamaz.")
        self._targeted_score = value

    # Puani beceri carpaniyla carpip tam sayi odul dondurur
    def calculate_rewards(self):
        return int(self.points * self.SKILL_MULTIPLIER)

    # Skoru hedef skor ile karsilastirir
    def check_unlock_condition(self, progress):
        return progress >= self.targeted_score

    # Beceri basarimini hedef skoruyla birlikte sozluge cevirir
    def to_dict(self):
        data = super().to_dict()
        data["targeted_score"] = self.targeted_score
        return data


# Acilana kadar basligi gizli kalan basarim sinifi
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

    # Gizli basarimi gizli hedefiyle birlikte sozluge cevirir
    def to_dict(self):
        data = super().to_dict()
        data["secret_target"] = self.secret_target
        return data


# Belirli bir surenin altinda bitirmeye dayali hiz basarimi sinifi
class TimeAttackAchievement(AchievementBase):
    SPEED_BONUS = 25

    # Ortak alanlari taban sinifa iletir ve azami sureyi atar
    def __init__(self, achievement_id, player_id, game_id, points, max_seconds, title="Isimsiz basarim"):
        super().__init__(achievement_id, player_id, game_id, points, title)
        self.max_seconds = max_seconds

    # Azami sure sinirini saniye cinsinden dondurur
    @property
    def max_seconds(self):
        return self._max_seconds

    # Azami surenin pozitif bir sayi olmasini dogrular
    @max_seconds.setter
    def max_seconds(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError("max_seconds sayi olmalidir.")
        if value <= 0:
            raise ValueError("max_seconds 0 ya da negatif olamaz.")
        self._max_seconds = value

    # Hiz bonusu ekleyerek toplam odulu hesaplar
    def calculate_rewards(self):
        return self.points + self.SPEED_BONUS

    # Bitirme suresinin pozitif ve sure sinirinin altinda olup olmadigini kontrol eder
    def check_unlock_condition(self, progress):
        return 0 < progress <= self.max_seconds

    # Hiz basarimini sure siniriyla birlikte sozluge cevirir
    def to_dict(self):
        data = super().to_dict()
        data["max_seconds"] = self.max_seconds
        return data


ACHIEVEMENT_TYPES = {
    "StoryAchievement": StoryAchievement,
    "SocialAchievement": SocialAchievement,
    "SkillAchievement": SkillAchievement,
    "HiddenAchievement": HiddenAchievement,
    "TimeAttackAchievement": TimeAttackAchievement,
}


# Basarim tanimlama, acma, geri alma ve istatistik is kurallarini yonetir
class AchievementService:

    # Basarim deposu ile servisi baslatir
    def __init__(self, repository):
        self._repository = repository

    # Yeni bir basarimi depoya kaydeder
    def define_achievement(self, achievement):
        self._repository.add(achievement)
        return achievement

    # Kosul saglaniyorsa basarimi acar, saglanmiyorsa hata firlatir
    def unlock_achievement(self, achievement_id, progress):
        achievement = self._repository.find_by_id(achievement_id)
        if not achievement.check_unlock_condition(progress):
            raise AchievementError("Acilma kosulu saglanmadi.")
        achievement.unlock()
        return achievement

    # Acik durumdaki bir basarimi geri alir
    def revoke_achievement(self, achievement_id):
        achievement = self._repository.find_by_id(achievement_id)
        achievement.revoke()
        return achievement

    # Oyuncunun acilmis basarimlarindaki toplam taban puanini hesaplar
    def calculate_total_points(self, player_id):
        achievements = self._repository.filter_by_player(player_id)
        return sum(a.points for a in achievements if a.status == AchievementStatus.UNLOCKED)

    # Oyuncunun acilmis basarimlarindan kazandigi toplam odul puanini hesaplar
    def calculate_total_rewards(self, player_id):
        achievements = self._repository.filter_by_player(player_id)
        return sum(a.calculate_rewards() for a in achievements if a.status == AchievementStatus.UNLOCKED)

    # Oyuncunun belirli bir oyunda actigi basarimlari listeler
    def get_unlocked_by_game(self, player_id, game_id):
        achievements = self._repository.filter_by_player(player_id)
        return [
            a for a in achievements
            if a.game_id == game_id and a.status == AchievementStatus.UNLOCKED
        ]

    # Oyuncunun basarim istatistiklerini ve tamamlanma oranini dondurur
    def get_player_stats(self, player_id):
        achievements = self._repository.filter_by_player(player_id)
        total = len(achievements)
        unlocked = sum(1 for a in achievements if a.status == AchievementStatus.UNLOCKED)
        in_progress = sum(1 for a in achievements if a.status == AchievementStatus.IN_PROGRESS)
        locked = sum(1 for a in achievements if a.status == AchievementStatus.LOCKED)
        revoked = sum(1 for a in achievements if a.status == AchievementStatus.REVOKED)
        rate = AchievementBase.calculate_percentage(unlocked, total) if total > 0 else 0.0
        return {
            "total": total,
            "unlocked": unlocked,
            "in_progress": in_progress,
            "locked": locked,
            "revoked": revoked,
            "total_points": self.calculate_total_points(player_id),
            "total_rewards": self.calculate_total_rewards(player_id),
            "completion_rate": rate,
        }

    # Oturum ilerlemesine gore oyuncunun ilgili oyundaki basarim durumlarini gunceller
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


# Oyuncular arasi arkadaslik iliskilerini ve sosyal sorgulari yonetir
class SocialService:

    # Bos arkadaslik haritasiyla servisi baslatir
    def __init__(self):
        self._friends = {}

    # Iki oyuncu arasinda karsilikli arkadaslik iliskisi kurar
    def add_friend(self, player_id, friend_id):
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

    # Iki oyuncu arasindaki arkadaslik iliskisini karsilikli kaldirir
    def remove_friend(self, player_id, friend_id):
        if friend_id not in self._friends.get(player_id, set()):
            raise FriendError("Bu kullanici ile hali hazirda arkadas degilsiniz.")
        self._friends[player_id].remove(friend_id)
        self._friends[friend_id].remove(player_id)

    # Oyuncunun arkadas listesinin bir kopyasini dondurur
    def get_friends(self, player_id):
        return list(self._friends.get(player_id, set()))

    # Iki oyuncunun arkadas olup olmadigini kontrol eder
    def are_friends(self, player_id, other_player_id):
        return other_player_id in self._friends.get(player_id, set())

    # Oyuncunun toplam arkadas sayisini dondurur
    def get_friend_count(self, player_id):
        return len(self._friends.get(player_id, set()))

    # Iki oyuncunun ortak arkadaslarini sirali liste olarak dondurur
    def get_mutual_friends(self, player_id, other_player_id):
        first = self._friends.get(player_id, set())
        second = self._friends.get(other_player_id, set())
        return sorted(first & second)

    # Ortak arkadas sayisina gore yeni arkadas onerileri uretir
    def suggest_friends(self, player_id):
        direct_friends = self._friends.get(player_id, set())
        counts = {}
        for friend in direct_friends:
            for candidate in self._friends.get(friend, set()):
                if candidate == player_id or candidate in direct_friends:
                    continue
                counts[candidate] = counts.get(candidate, 0) + 1
        ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
        return [candidate for candidate, _ in ranked]


# Genel, oyun bazli ve arkadas bazli liderlik tablolarini uretir
class LeaderboardService:

    # Basarim servisi ve depo bagimliliklariyla servisi baslatir
    def __init__(self, achievement_service, repository):
        self._achievement_service = achievement_service
        self._repository = repository

    # Tum oyuncularin puan siralamasini buyukten kucuge dondurur
    def get_leaderboard(self, limit=None):
        player_ids = {a.player_id for a in self._repository.get_all()}
        leaderboard = [
            (pid, self._achievement_service.calculate_total_points(pid))
            for pid in player_ids
        ]
        leaderboard.sort(key=lambda pair: (-pair[1], pair[0]))
        return leaderboard[:limit]

    # Belirli bir oyun icin oyuncularin puan siralamasini dondurur
    def get_game_leaderboard(self, game_id, limit=None):
        game_items = self._repository.filter_by_game(game_id)
        totals = {}
        for item in game_items:
            totals.setdefault(item.player_id, 0)
            if item.status == AchievementStatus.UNLOCKED:
                totals[item.player_id] += item.points
        leaderboard = sorted(totals.items(), key=lambda pair: (-pair[1], pair[0]))
        return leaderboard[:limit]

    # Oyuncu ve arkadaslari arasindaki liderlik tablosunu dondurur
    def get_friends_leaderboard(self, player_id, social_service, limit=None):
        participants = set(social_service.get_friends(player_id))
        participants.add(player_id)
        leaderboard = [
            (pid, self._achievement_service.calculate_total_points(pid))
            for pid in participants
        ]
        leaderboard.sort(key=lambda pair: (-pair[1], pair[0]))
        return leaderboard[:limit]

    # Oyuncunun genel liderlik tablosundaki sirasini (1 tabanli) dondurur
    def get_player_rank(self, player_id):
        for index, (pid, _) in enumerate(self.get_leaderboard(), start=1):
            if pid == player_id:
                return index
        return None
