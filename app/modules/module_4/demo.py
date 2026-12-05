from .implementations import (
    StoryAchievement,
    SkillAchievement,
    SocialAchievement,
    AchievementService,
    SocialService,
    LeaderboardService,
)
from .repository import AchievementRepository
from .exceptions import AchievementError


# Bolum basligini ekrana yazdirir
def print_title(text):
    print("\n=== " + text + " ===")


# Verilen islemi calistirir, hata olursa programi durdurmadan mesajini yazdirir
def try_action(title, action):
    try:
        action()
    except (AchievementError, ValueError, TypeError) as error:
        print(title, "->", type(error).__name__ + ":", error)


# Ayni metot cagrisinin her basarim turunde farkli sonuc verdigini gosterir
def show_polymorphism(achievements):
    print_title("Cok bicimlilik")
    for a in achievements:
        print(type(a).__name__, "odul:", a.calculate_rewards())
    for a in achievements:
        print(type(a).__name__, "ilerleme 2 ile acilir mi:", a.check_unlock_condition(2))


# Ilerleme sonucu acilan basarimlarin numaralarini yazdirir
def print_unlocked(player_id, game_id, progress, service):
    opened = service.update_progress(player_id, game_id, progress)
    ids = [a.achievement_id for a in opened]
    print("Oyuncu", player_id, "ilerleme", progress, "-> acilanlar:", ids)


# Basarim tanimlama, ilerleme, puan ve liderlik tablosu senaryosu
def run_achievement_scenario(service, board):
    print_title("Basarim tanimlama")
    story = service.define_achievement(StoryAchievement(1, 10, 100, 50, 2))
    skill = service.define_achievement(SkillAchievement(2, 10, 100, 80, 500))
    social = service.define_achievement(SocialAchievement(3, 10, 100, 40, 3))
    service.define_achievement(StoryAchievement(4, 20, 100, 70, 1))
    service.define_achievement(StoryAchievement(5, 10, 200, 60, 1))
    print("5 basarim tanimlandi")

    show_polymorphism([story, skill, social])

    print_title("Classmethod ve staticmethod")
    from_data = SkillAchievement.from_dict(
        {"achievement_id": 6, "player_id": 30, "game_id": 100, "points": 100, "targeted_score": 200}
    )
    print("from_dict ile uretilen:", type(from_data).__name__, from_data.points)
    print("Ilerleme yuzdesi:", SkillAchievement.calculate_percentage(50, 200))
    print("Puan gecerli mi (-5):", SkillAchievement.is_valid_points(-5))

    print_title("Oturum bitisi: ilerleme guncelleme")
    print_unlocked(10, 100, 2, service)
    print("Skill durumu:", skill.status.value, "| Social durumu:", social.status.value)
    print_unlocked(10, 100, 500, service)
    print_unlocked(20, 100, 1, service)

    print_title("Puan ve liderlik tablosu")
    print("Oyuncu 10 toplam puan:", service.calculate_total_points(10))
    print("Liderlik tablosu:", board.get_leaderboard())
    print("Ilk 1 oyuncu:", board.get_leaderboard(limit=1))

    print_title("Basarimi geri alma")
    service.revoke_achievement(2)
    print("Geri alindiktan sonra oyuncu 10 puani:", service.calculate_total_points(10))


# Arkadas ekleme, listeleme ve cikarma senaryosu
def run_social_scenario(social_service):
    print_title("Arkadaslik")
    social_service.add_friend(10, 20)
    social_service.add_friend(10, 30)
    print("Oyuncu 10 arkadaslari:", sorted(social_service.get_friends(10)))
    print("Oyuncu 20 arkadaslari:", social_service.get_friends(20))
    social_service.remove_friend(10, 20)
    print("Cikarma sonrasi oyuncu 10:", social_service.get_friends(10))


# Gecersiz islemlerin program cokmeden hata verdigini gosterir
def run_error_scenario(service, social_service):
    print_title("Hata yonetimi")
    try_action("Zaten acik basarimi acma", lambda: service.unlock_achievement(1, 5))
    try_action("Olmayan basarim", lambda: service.unlock_achievement(99, 1))
    try_action("Ayni ID'yi tekrar ekleme", lambda: service.define_achievement(StoryAchievement(1, 10, 100, 50, 2)))
    service.define_achievement(StoryAchievement(7, 40, 100, 10, 5))
    try_action("Kosul saglanmadan acma", lambda: service.unlock_achievement(7, 1))
    try_action("Negatif puan", lambda: StoryAchievement(8, 40, 100, -5, 1))
    try_action("Gecersiz tip", lambda: SkillAchievement(9, 40, 100, 10, "yuksek"))
    try_action("Negatif ilerleme", lambda: service.update_progress(10, 100, -1))
    try_action("Kendini arkadas ekleme", lambda: social_service.add_friend(10, 10))
    try_action("Arkadas olmayani cikarma", lambda: social_service.remove_friend(10, 99))


# Demo senaryosunu bastan sona calistirir
def main():
    repo = AchievementRepository()
    service = AchievementService(repo)
    social_service = SocialService()
    board = LeaderboardService(service, repo)

    run_achievement_scenario(service, board)
    run_social_scenario(social_service)
    run_error_scenario(service, social_service)


if __name__ == "__main__":
    main()