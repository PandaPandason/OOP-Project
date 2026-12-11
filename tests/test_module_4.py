import pytest

from app.modules.module_4.base import AchievementBase, AchievementStatus
from app.modules.module_4.exceptions import (
    AchievementError,
    AchievementNotFoundError,
    DuplicateAchievementError,
    InvalidStatusTransitionError,
    FriendError,
)
from app.modules.module_4.implementations import (
    ACHIEVEMENT_TYPES,
    AchievementService,
    HiddenAchievement,
    SkillAchievement,
    SocialAchievement,
    StoryAchievement,
    TimeAttackAchievement,
    LeaderboardService,
    SocialService,
)
from app.modules.module_4.repository import AchievementRepository



# ---------------------------------------------------------------
# Yardimci fonksiyonlar: testlerin ortak hazirligi
# ---------------------------------------------------------------

# Varsayilan degerlerle hikaye basarimi uretir
def make_story(achievement_id=1, player_id=10, game_id=100, points=50, chapter=2):
    return StoryAchievement(achievement_id, player_id, game_id, points, chapter)


# Varsayilan degerlerle beceri basarimi uretir
def make_skill(achievement_id=2, player_id=10, game_id=100, points=80, target=500):
    return SkillAchievement(achievement_id, player_id, game_id, points, target)


# Varsayilan degerlerle sosyal basarim uretir
def make_social(achievement_id=3, player_id=10, game_id=100, points=40, friends=3):
    return SocialAchievement(achievement_id, player_id, game_id, points, friends)


# Varsayilan degerlerle gizli basarim uretir
def make_hidden(achievement_id=4, player_id=10, game_id=100, points=50, title="Gizli Hazine", target=7):
    return HiddenAchievement(achievement_id, player_id, game_id, points, title, target)


# Varsayilan degerlerle hiz basarimi uretir
def make_time_attack(achievement_id=5, player_id=10, game_id=100, points=60, max_seconds=45):
    return TimeAttackAchievement(achievement_id, player_id, game_id, points, max_seconds)


# Bos bir repository ve ona bagli servis uretir
def make_service():
    repo = AchievementRepository()
    return repo, AchievementService(repo)


# ---------------------------------------------------------------
# 1. Basarim olusturma testleri
# ---------------------------------------------------------------

# Hikaye basarimi alanlari dogru atanir
def test_story_creation_sets_fields():
    a = make_story()
    assert a.achievement_id == 1
    assert a.player_id == 10
    assert a.game_id == 100
    assert a.points == 50
    assert a.chapter == 2


# Beceri basarimi alanlari dogru atanir
def test_skill_creation_sets_fields():
    a = make_skill()
    assert a.points == 80
    assert a.targeted_score == 500


# Sosyal basarim alanlari dogru atanir
def test_social_creation_sets_fields():
    a = make_social()
    assert a.points == 40
    assert a.required_friends == 3


# Yeni basarim kilitli durumda baslar
def test_new_achievement_starts_locked():
    assert make_story().status == AchievementStatus.LOCKED


# Soyut taban sinifindan dogrudan nesne uretilemez
def test_base_class_cannot_be_instantiated():
    with pytest.raises(TypeError):
        AchievementBase(1, 1, 1, 10)


# Alt siniflar soyut metotlari ezdigi icin nesne uretilebilir
def test_subclasses_are_instances_of_base():
    for a in [make_story(), make_skill(), make_social()]:
        assert isinstance(a, AchievementBase)


# Negatif puan reddedilir
def test_negative_points_raises_value_error():
    with pytest.raises(ValueError):
        make_story(points=-5)


# Sayi olmayan puan reddedilir
def test_non_numeric_points_raises_value_error():
    with pytest.raises(ValueError):
        make_story(points="abc")


# Bool deger puan olarak kabul edilmez
def test_bool_points_raises_value_error():
    with pytest.raises(ValueError):
        make_story(points=True)


# Sifir puan gecerlidir
def test_zero_points_is_valid():
    assert make_story(points=0).points == 0


# Puan sonradan setter ile degistirilebilir
def test_points_setter_updates_value():
    a = make_story()
    a.points = 99
    assert a.points == 99


# Setter gecersiz puani sonradan da reddeder
def test_points_setter_rejects_negative():
    a = make_story()
    with pytest.raises(ValueError):
        a.points = -1


# Bolum numarasi sifir olamaz
def test_zero_chapter_raises_value_error():
    with pytest.raises(ValueError):
        make_story(chapter=0)


# Bolum numarasi ondalik olamaz
def test_float_chapter_raises_type_error():
    with pytest.raises(TypeError):
        make_story(chapter=1.5)


# Hedef skor sifir olamaz
def test_zero_target_score_raises_value_error():
    with pytest.raises(ValueError):
        make_skill(target=0)


# Hedef skor sayi olmalidir
def test_non_number_target_score_raises_type_error():
    with pytest.raises(TypeError):
        make_skill(target="yuksek")


# Gereken arkadas sayisi sifir olamaz
def test_zero_required_friends_raises_value_error():
    with pytest.raises(ValueError):
        make_social(friends=0)


# Gereken arkadas sayisi tam sayi olmalidir
def test_float_required_friends_raises_type_error():
    with pytest.raises(TypeError):
        make_social(friends=2.5)


# Gecersiz tipte durum atamasi reddedilir
def test_invalid_status_assignment_raises_type_error():
    a = make_story()
    with pytest.raises(TypeError):
        a.status = "unlocked"


# Gecerli durum atamasi kabul edilir
def test_valid_status_assignment():
    a = make_story()
    a.status = AchievementStatus.IN_PROGRESS
    assert a.status == AchievementStatus.IN_PROGRESS


# ---------------------------------------------------------------
# 2. Odul ve acilma kosulu testleri (cok bicimlilik)
# ---------------------------------------------------------------

# Hikaye odulu: puan + bolum * bonus
def test_story_reward():
    assert make_story(points=50, chapter=2).calculate_rewards() == 70


# Beceri odulu: puan * carpan, tam sayi doner
def test_skill_reward_is_integer():
    reward = make_skill(points=100).calculate_rewards()
    assert reward == 150
    assert isinstance(reward, int)


# Sosyal odul: puan + arkadas * bonus
def test_social_reward():
    assert make_social(points=40, friends=3).calculate_rewards() == 55


# Ayni metot farkli turlerde farkli sonuc verir
def test_rewards_differ_between_types():
    rewards = [a.calculate_rewards() for a in [make_story(), make_skill(), make_social()]]
    assert len(set(rewards)) == 3


# Hikaye kosulu sinir degerlerinde dogru calisir
def test_story_unlock_condition_boundary():
    a = make_story(chapter=2)
    assert a.check_unlock_condition(1) is False
    assert a.check_unlock_condition(2) is True
    assert a.check_unlock_condition(3) is True


# Beceri kosulu sinir degerlerinde dogru calisir
def test_skill_unlock_condition_boundary():
    a = make_skill(target=500)
    assert a.check_unlock_condition(499) is False
    assert a.check_unlock_condition(500) is True


# Sosyal kosul sinir degerlerinde dogru calisir
def test_social_unlock_condition_boundary():
    a = make_social(friends=3)
    assert a.check_unlock_condition(2) is False
    assert a.check_unlock_condition(3) is True


# ---------------------------------------------------------------
# 3. Durum gecisi testleri
# ---------------------------------------------------------------

# Kilitli basarim acilabilir
def test_unlock_changes_status():
    a = make_story()
    a.unlock()
    assert a.status == AchievementStatus.UNLOCKED


# Acik basarim tekrar acilamaz
def test_unlock_twice_raises():
    a = make_story()
    a.unlock()
    with pytest.raises(InvalidStatusTransitionError):
        a.unlock()


# Acik basarim geri alinabilir
def test_revoke_after_unlock():
    a = make_story()
    a.unlock()
    a.revoke()
    assert a.status == AchievementStatus.REVOKED


# Kilitli basarim geri alinamaz
def test_revoke_locked_raises():
    with pytest.raises(InvalidStatusTransitionError):
        make_story().revoke()


# Geri alinmis basarim tekrar geri alinamaz
def test_revoke_twice_raises():
    a = make_story()
    a.unlock()
    a.revoke()
    with pytest.raises(InvalidStatusTransitionError):
        a.revoke()


# Geri alinmis basarim tekrar acilabilir (mevcut tasarim karari)
def test_unlock_after_revoke_is_allowed():
    a = make_story()
    a.unlock()
    a.revoke()
    a.unlock()
    assert a.status == AchievementStatus.UNLOCKED


# Durum gecis hatalari modul hata sinifinin alt sinifidir
def test_transition_error_is_achievement_error():
    with pytest.raises(AchievementError):
        make_story().revoke()


# ---------------------------------------------------------------
# 4. Repository testleri
# ---------------------------------------------------------------

# Eklenen basarim ID ile bulunur
def test_repository_add_and_find():
    repo = AchievementRepository()
    a = make_story()
    repo.add(a)
    assert repo.find_by_id(1) is a


# Ayni ID ikinci kez eklenemez
def test_repository_duplicate_id_raises():
    repo = AchievementRepository()
    repo.add(make_story())
    with pytest.raises(DuplicateAchievementError):
        repo.add(make_story())


# Olmayan ID aranirsa hata firlatilir
def test_repository_find_missing_raises():
    with pytest.raises(AchievementNotFoundError):
        AchievementRepository().find_by_id(99)


# Silinen basarim artik bulunamaz
def test_repository_remove():
    repo = AchievementRepository()
    repo.add(make_story())
    repo.remove(1)
    with pytest.raises(AchievementNotFoundError):
        repo.find_by_id(1)


# Olmayan basarim silinemez
def test_repository_remove_missing_raises():
    with pytest.raises(AchievementNotFoundError):
        AchievementRepository().remove(1)


# Oyuncuya gore filtre sadece o oyuncunun basarimlarini dondurur
def test_repository_filter_by_player():
    repo = AchievementRepository()
    repo.add(make_story(achievement_id=1, player_id=10))
    repo.add(make_story(achievement_id=2, player_id=10))
    repo.add(make_story(achievement_id=3, player_id=20))
    assert len(repo.filter_by_player(10)) == 2
    assert len(repo.filter_by_player(20)) == 1


# Oyuna gore filtre sadece o oyunun basarimlarini dondurur
def test_repository_filter_by_game():
    repo = AchievementRepository()
    repo.add(make_story(achievement_id=1, game_id=100))
    repo.add(make_story(achievement_id=2, game_id=200))
    result = repo.filter_by_game(200)
    assert [a.achievement_id for a in result] == [2]


# Eslesme yoksa filtre bos liste dondurur
def test_repository_filter_no_match_returns_empty_list():
    repo = AchievementRepository()
    repo.add(make_story())
    assert repo.filter_by_player(999) == []
    assert repo.filter_by_game(999) == []


# get_all kopya dondurur, listeyi degistirmek depoyu bozmaz
def test_repository_get_all_returns_copy():
    repo = AchievementRepository()
    repo.add(make_story())
    items = repo.get_all()
    items.clear()
    assert len(repo.get_all()) == 1


# ---------------------------------------------------------------
# 5. Puan toplama testleri
# ---------------------------------------------------------------

# Hic basarim acilmadiysa toplam puan sifirdir
def test_total_points_zero_when_nothing_unlocked():
    repo, service = make_service()
    service.define_achievement(make_story())
    assert service.calculate_total_points(10) == 0


# Sadece acik basarimlarin puani toplanir
def test_total_points_counts_only_unlocked():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, points=50))
    service.define_achievement(make_skill(achievement_id=2, points=80))
    service.unlock_achievement(1, 5)
    assert service.calculate_total_points(10) == 50


# Birden fazla acik basarimin puani toplanir
def test_total_points_sums_multiple_unlocked():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, points=50))
    service.define_achievement(make_skill(achievement_id=2, points=80))
    service.unlock_achievement(1, 5)
    service.unlock_achievement(2, 500)
    assert service.calculate_total_points(10) == 130


# Geri alinan basarimin puani toplamdan duser
def test_total_points_drops_after_revoke():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, points=50))
    service.unlock_achievement(1, 5)
    service.revoke_achievement(1)
    assert service.calculate_total_points(10) == 0


# Baska oyuncunun puani toplama karismaz
def test_total_points_ignores_other_players():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, player_id=10, points=50))
    service.define_achievement(make_story(achievement_id=2, player_id=20, points=70))
    service.unlock_achievement(1, 5)
    service.unlock_achievement(2, 5)
    assert service.calculate_total_points(10) == 50
    assert service.calculate_total_points(20) == 70


# Kayitli olmayan oyuncunun toplam puani sifirdir
def test_total_points_unknown_player_is_zero():
    repo, service = make_service()
    assert service.calculate_total_points(999) == 0


# ---------------------------------------------------------------
# 6. Servis testleri
# ---------------------------------------------------------------

# Kosul saglanmazsa servis basarimi acmaz ve hata firlatir
def test_service_unlock_condition_not_met_raises():
    repo, service = make_service()
    service.define_achievement(make_skill(achievement_id=2, target=500))
    with pytest.raises(AchievementError):
        service.unlock_achievement(2, 10)
    assert repo.find_by_id(2).status == AchievementStatus.LOCKED


# Olmayan basarimi acmaya calismak hata verir
def test_service_unlock_missing_raises():
    repo, service = make_service()
    with pytest.raises(AchievementNotFoundError):
        service.unlock_achievement(99, 1)


# Kosul saglanan basarim ilerlemeyle acilir
def test_update_progress_unlocks_when_condition_met():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, chapter=2))
    opened = service.update_progress(10, 100, 3)
    assert [a.achievement_id for a in opened] == [1]
    assert repo.find_by_id(1).status == AchievementStatus.UNLOCKED


# Kosul saglanmayan ama ilerleme olan basarim IN_PROGRESS olur
def test_update_progress_sets_in_progress():
    repo, service = make_service()
    service.define_achievement(make_skill(achievement_id=2, target=500))
    opened = service.update_progress(10, 100, 3)
    assert opened == []
    assert repo.find_by_id(2).status == AchievementStatus.IN_PROGRESS


# Baska oyunun basarimina dokunulmaz
def test_update_progress_ignores_other_game():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, game_id=100))
    service.define_achievement(make_story(achievement_id=2, game_id=200))
    service.update_progress(10, 100, 3)
    assert repo.find_by_id(2).status == AchievementStatus.LOCKED


# Negatif ilerleme hata verir
def test_update_progress_negative_raises():
    repo, service = make_service()
    with pytest.raises(ValueError):
        service.update_progress(10, 100, -1)


# Zaten acik basarim ikinci kez acilmaz
def test_update_progress_skips_already_unlocked():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, chapter=2))
    service.update_progress(10, 100, 3)
    assert service.update_progress(10, 100, 3) == []


# ---------------------------------------------------------------
# 7. SocialService testleri
# ---------------------------------------------------------------

# Arkadaslik iki yonlu kaydedilir
def test_add_friend_is_mutual():
    social = SocialService()
    social.add_friend(1, 2)
    assert social.get_friends(1) == [2]
    assert social.get_friends(2) == [1]


# Oyuncu kendini arkadas ekleyemez
def test_add_self_as_friend_raises():
    with pytest.raises(FriendError):
        SocialService().add_friend(1, 1)


# Ayni arkadas ikinci kez eklenemez
def test_add_duplicate_friend_raises():
    social = SocialService()
    social.add_friend(1, 2)
    with pytest.raises(FriendError):
        social.add_friend(1, 2)


# Ters yonden tekrar ekleme de hata verir
def test_add_duplicate_friend_reverse_order_raises():
    social = SocialService()
    social.add_friend(1, 2)
    with pytest.raises(FriendError):
        social.add_friend(2, 1)


# Baskasiyla arkadas olan oyuncu yeni biriyle arkadas olabilir
def test_add_friend_works_when_friend_has_other_friends():
    social = SocialService()
    social.add_friend(2, 3)
    social.add_friend(1, 3)
    assert sorted(social.get_friends(3)) == [1, 2]


# Arkadasligi kaldirmak iki tarafi da temizler
def test_remove_friend_removes_both_sides():
    social = SocialService()
    social.add_friend(1, 2)
    social.remove_friend(1, 2)
    assert social.get_friends(1) == []
    assert social.get_friends(2) == []


# Arkadas olmayan kisiyi cikarmak hata verir
def test_remove_non_friend_raises():
    with pytest.raises(FriendError):
        SocialService().remove_friend(1, 2)


# Kaydi olmayan oyuncunun arkadas listesi bostur
def test_get_friends_unknown_player_returns_empty_list():
    assert SocialService().get_friends(999) == []


# Dondurulen liste degistirilse bile ic veri bozulmaz
def test_get_friends_returns_copy():
    social = SocialService()
    social.add_friend(1, 2)
    social.get_friends(1).clear()
    assert social.get_friends(1) == [2]


# ---------------------------------------------------------------
# 8. LeaderboardService testleri
# ---------------------------------------------------------------

# Liderlik tablosu puana gore buyukten kucuge siralanir
def test_leaderboard_sorted_descending():
    repo, service = make_service()
    board = LeaderboardService(service, repo)
    service.define_achievement(make_story(achievement_id=1, player_id=10, points=50))
    service.define_achievement(make_story(achievement_id=2, player_id=20, points=80))
    service.unlock_achievement(1, 5)
    service.unlock_achievement(2, 5)
    assert board.get_leaderboard() == [(20, 80), (10, 50)]


# Limit verilince sadece ilk N oyuncu doner
def test_leaderboard_limit():
    repo, service = make_service()
    board = LeaderboardService(service, repo)
    for i, pid in enumerate([10, 20, 30], start=1):
        service.define_achievement(make_story(achievement_id=i, player_id=pid, points=i * 10))
        service.unlock_achievement(i, 5)
    assert board.get_leaderboard(limit=2) == [(30, 30), (20, 20)]


# Basarim yokken tablo bos liste doner
def test_leaderboard_empty_when_no_achievements():
    repo, service = make_service()
    assert LeaderboardService(service, repo).get_leaderboard() == []


# Hic basarimi acmamis oyuncu tabloda sifir puanla yer alir
def test_leaderboard_includes_zero_point_players():
    repo, service = make_service()
    board = LeaderboardService(service, repo)
    service.define_achievement(make_story(achievement_id=1, player_id=10))
    assert board.get_leaderboard() == [(10, 0)]


# Limit toplam oyuncu sayisindan buyukse hepsi doner
def test_leaderboard_limit_larger_than_players():
    repo, service = make_service()
    board = LeaderboardService(service, repo)
    service.define_achievement(make_story(achievement_id=1, player_id=10))
    assert len(board.get_leaderboard(limit=10)) == 1


# ---------------------------------------------------------------
# 9. Classmethod ve staticmethod testleri
# ---------------------------------------------------------------

# from_dict cagrildigi alt siniftan nesne uretir
def test_from_dict_creates_subclass_instance():
    data = {"achievement_id": 1, "player_id": 10, "game_id": 100, "points": 50, "chapter": 2}
    a = StoryAchievement.from_dict(data)
    assert isinstance(a, StoryAchievement)
    assert a.chapter == 2


# Eksik alanli sozlukten nesne uretilemez
def test_from_dict_missing_field_raises_type_error():
    with pytest.raises(TypeError):
        StoryAchievement.from_dict({"achievement_id": 1})


# from_dict_list her sozluk icin bir nesne uretir
def test_from_dict_list_creates_all_objects():
    rows = [
        {"achievement_id": 1, "player_id": 10, "game_id": 100, "points": 50, "chapter": 2},
        {"achievement_id": 2, "player_id": 10, "game_id": 100, "points": 80, "chapter": 5},
    ]
    result = StoryAchievement.from_dict_list(rows)
    assert [a.chapter for a in result] == [2, 5]


# Bos liste verilirse bos liste doner
def test_from_dict_list_empty_returns_empty_list():
    assert StoryAchievement.from_dict_list([]) == []


# Yuzde hesabi 100'u gecmez
def test_calculate_percentage_caps_at_100():
    assert AchievementBase.calculate_percentage(250, 500) == 50
    assert AchievementBase.calculate_percentage(900, 500) == 100


# Hedef sifir ise yuzde hesabi hata verir
def test_calculate_percentage_zero_target_raises():
    with pytest.raises(ValueError):
        AchievementBase.calculate_percentage(10, 0)


# Hedef negatif ise yuzde hesabi hata verir
def test_calculate_percentage_negative_target_raises():
    with pytest.raises(ValueError):
        AchievementBase.calculate_percentage(10, -5)


# Negatif puan gecersiz sayilir
def test_is_valid_points_negative_is_false():
    assert AchievementBase.is_valid_points(-5) is False


# Pozitif ve sifir puan gecerli sayilir
def test_is_valid_points_accepts_zero_and_positive():
    assert AchievementBase.is_valid_points(0) is True
    assert AchievementBase.is_valid_points(10) is True


# Bool ve yazi gecersiz sayilir
def test_is_valid_points_rejects_bool_and_text():
    assert AchievementBase.is_valid_points(True) is False
    assert AchievementBase.is_valid_points("10") is False


# ---------------------------------------------------------------
# 10. Baslik ve gizli basarim testleri
# ---------------------------------------------------------------

# Baslik verilmezse varsayilan baslik kullanilir
def test_default_title_is_set():
    assert make_story().title == "Isimsiz basarim"


# Bos baslik reddedilir
def test_empty_title_raises_value_error():
    with pytest.raises(ValueError):
        make_hidden(title="   ")


# Yazi olmayan baslik reddedilir
def test_non_string_title_raises_type_error():
    with pytest.raises(TypeError):
        make_hidden(title=123)


# Normal basarimda gorunen baslik gercek basliktir
def test_normal_achievement_display_title_is_title():
    assert make_story().get_display_title() == make_story().title


# Gizli basarim olusturulunca alanlar dogru atanir
def test_hidden_creation_sets_fields():
    a = make_hidden()
    assert a.title == "Gizli Hazine"
    assert a.secret_target == 7
    assert a.status == AchievementStatus.LOCKED


# Gizli basarimin basligi acilana kadar gizlidir
def test_hidden_title_masked_while_locked():
    assert make_hidden().get_display_title() == "???"


# Gizli basarim ilerlemedeyken de basligi gostermez
def test_hidden_title_masked_while_in_progress():
    a = make_hidden()
    a.status = AchievementStatus.IN_PROGRESS
    assert a.get_display_title() == "???"


# Gizli basarim acilinca gercek baslik gorunur
def test_hidden_title_revealed_after_unlock():
    a = make_hidden()
    a.unlock()
    assert a.get_display_title() == "Gizli Hazine"


# Geri alinan gizli basarimin basligi tekrar gizlenir
def test_hidden_title_masked_again_after_revoke():
    a = make_hidden()
    a.unlock()
    a.revoke()
    assert a.get_display_title() == "???"


# Gercek baslik gizliyken bile alan olarak okunabilir
def test_hidden_real_title_still_stored():
    assert make_hidden().title == "Gizli Hazine"


# Gizli basarim odulu puan * gizli carpandir
def test_hidden_reward():
    assert make_hidden(points=50).calculate_rewards() == 150


# Gizli basarim kosulu sinir degerinde dogru calisir
def test_hidden_unlock_condition_boundary():
    a = make_hidden(target=7)
    assert a.check_unlock_condition(6) is False
    assert a.check_unlock_condition(7) is True


# Gizli hedef sifir olamaz
def test_hidden_zero_secret_target_raises_value_error():
    with pytest.raises(ValueError):
        make_hidden(target=0)


# Gizli hedef sayi olmalidir
def test_hidden_non_number_secret_target_raises_type_error():
    with pytest.raises(TypeError):
        make_hidden(target="cok")


# Gizli basarim servis uzerinden ilerlemeyle acilir
def test_hidden_unlocked_by_update_progress():
    repo, service = make_service()
    service.define_achievement(make_hidden(achievement_id=4, target=7))
    opened = service.update_progress(10, 100, 7)
    assert [a.achievement_id for a in opened] == [4]


# Gizli basarim from_dict ile uretilebilir
def test_hidden_from_dict():
    data = {"achievement_id": 4, "player_id": 10, "game_id": 100,
            "points": 50, "title": "Sir", "secret_target": 3}
    a = HiddenAchievement.from_dict(data)
    assert isinstance(a, HiddenAchievement)
    assert a.get_display_title() == "???"


# Ayni cagri normal basarimda baslik, gizli basarimda maske dondurur
def test_display_title_polymorphism():
    titles = [a.get_display_title() for a in [make_story(), make_hidden()]]
    assert titles == ["Isimsiz basarim", "???"]


# ---------------------------------------------------------------
# 11. TimeAttackAchievement testleri
# ---------------------------------------------------------------

# Hiz basarimi alanlari dogru atanir
def test_time_attack_creation_sets_fields():
    a = make_time_attack()
    assert a.points == 60
    assert a.max_seconds == 45
    assert a.status == AchievementStatus.LOCKED


# Hiz basarimi sure siniri sifir veya negatif olamaz
def test_time_attack_non_positive_seconds_raises():
    with pytest.raises(ValueError):
        make_time_attack(max_seconds=0)
    with pytest.raises(ValueError):
        make_time_attack(max_seconds=-10)


# Hiz basarimi sure siniri sayi olmalidir
def test_time_attack_invalid_type_raises():
    with pytest.raises(TypeError):
        make_time_attack(max_seconds="hizli")
    with pytest.raises(TypeError):
        make_time_attack(max_seconds=True)


# Hiz basarimi odulu puan + hiz bonusudur
def test_time_attack_reward():
    assert make_time_attack(points=60).calculate_rewards() == 85


# Hiz basarimi sadece pozitif ve sinir icindeki surede acilir
def test_time_attack_unlock_condition_boundary():
    a = make_time_attack(max_seconds=45)
    assert a.check_unlock_condition(0) is False
    assert a.check_unlock_condition(30) is True
    assert a.check_unlock_condition(45) is True
    assert a.check_unlock_condition(46) is False


# ---------------------------------------------------------------
# 12. Sozluk donusumu (to_dict) ve ozet (get_summary) testleri
# ---------------------------------------------------------------

# Alt siniflar to_dict ile kendi ozel alanlarini da dondurur
def test_subclasses_to_dict_include_specific_fields():
    assert make_story().to_dict()["chapter"] == 2
    assert make_skill().to_dict()["targeted_score"] == 500
    assert make_social().to_dict()["required_friends"] == 3
    assert make_hidden().to_dict()["secret_target"] == 7
    assert make_time_attack().to_dict()["max_seconds"] == 45


# get_summary durum, gorunen baslik ve odul bilgisini icerir
def test_get_summary_uses_display_title_and_reward():
    hidden = make_hidden(points=50, title="Sirli Oda")
    assert hidden.get_summary() == "[locked] ??? (150 odul)"
    hidden.unlock()
    assert hidden.get_summary() == "[unlocked] Sirli Oda (150 odul)"


# ---------------------------------------------------------------
# 13. Gelismis Repository testleri (filtreler ve JSON)
# ---------------------------------------------------------------

# Duruma gore filtre sadece eslesen durumdaki basarimlari dondurur
def test_repository_filter_by_status():
    repo = AchievementRepository()
    a1 = make_story(achievement_id=1)
    a2 = make_skill(achievement_id=2)
    a1.unlock()
    repo.add(a1)
    repo.add(a2)
    unlocked = repo.filter_by_status(AchievementStatus.UNLOCKED)
    assert [a.achievement_id for a in unlocked] == [1]


# Durum filtresine gecersiz tip verilirse TypeError firlatir
def test_repository_filter_by_status_invalid_type_raises():
    with pytest.raises(TypeError):
        AchievementRepository().filter_by_status("unlocked")


# Ture gore filtre sadece ilgili alt sinif nesnelerini dondurur
def test_repository_filter_by_type():
    repo = AchievementRepository()
    repo.add(make_story(achievement_id=1))
    repo.add(make_skill(achievement_id=2))
    repo.add(make_time_attack(achievement_id=3))
    result = repo.filter_by_type(TimeAttackAchievement)
    assert [a.achievement_id for a in result] == [3]


# Tur filtresine sinif disi deger verilirse TypeError firlatir
def test_repository_filter_by_type_invalid_raises():
    with pytest.raises(TypeError):
        AchievementRepository().filter_by_type("StoryAchievement")


# count metodu depodaki toplam kayit sayisini dondurur
def test_repository_count():
    repo = AchievementRepository()
    assert repo.count() == 0
    repo.add(make_story(achievement_id=1))
    repo.add(make_skill(achievement_id=2))
    assert repo.count() == 2


# Basarimlar JSON dosyasina kaydedilip ayni durumla geri yuklenebilir
def test_repository_save_and_load_json(tmp_path):
    file_path = tmp_path / "achievements.json"
    repo = AchievementRepository()
    story = make_story(achievement_id=1, points=50, chapter=3)
    story.unlock()
    hidden = make_hidden(achievement_id=2, title="Gizli", target=5)
    speed = make_time_attack(achievement_id=3, max_seconds=30)
    repo.add(story)
    repo.add(hidden)
    repo.add(speed)
    repo.save_to_json(file_path)

    restored = AchievementRepository()
    loaded = restored.load_from_json(file_path, ACHIEVEMENT_TYPES)
    assert len(loaded) == 3
    assert isinstance(restored.find_by_id(1), StoryAchievement)
    assert restored.find_by_id(1).status == AchievementStatus.UNLOCKED
    assert isinstance(restored.find_by_id(2), HiddenAchievement)
    assert isinstance(restored.find_by_id(3), TimeAttackAchievement)


# JSON dosyasinda bilinmeyen basarim turu varsa hata firlatir
def test_repository_load_unknown_type_raises(tmp_path):
    file_path = tmp_path / "bad.json"
    file_path.write_text('[{"type": "UnknownType", "achievement_id": 1}]', encoding="utf-8")
    with pytest.raises(AchievementError):
        AchievementRepository().load_from_json(file_path, ACHIEVEMENT_TYPES)


# ---------------------------------------------------------------
# 14. Gelismis AchievementService testleri
# ---------------------------------------------------------------

# calculate_total_rewards sadece acilmis basarimlarin odullerini toplar
def test_calculate_total_rewards():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, points=50, chapter=2))
    service.define_achievement(make_time_attack(achievement_id=2, points=60, max_seconds=45))
    service.define_achievement(make_skill(achievement_id=3, points=100, target=500))
    service.unlock_achievement(1, 2)
    service.unlock_achievement(2, 30)
    assert service.calculate_total_rewards(10) == 70 + 85


# get_unlocked_by_game sadece ilgili oyunda acilmis basarimlari dondurur
def test_get_unlocked_by_game():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, game_id=100))
    service.define_achievement(make_story(achievement_id=2, game_id=200))
    service.define_achievement(make_skill(achievement_id=3, game_id=100))
    service.unlock_achievement(1, 5)
    service.unlock_achievement(2, 5)
    result = service.get_unlocked_by_game(10, 100)
    assert [a.achievement_id for a in result] == [1]


# get_player_stats oyuncunun tum durum sayilarini ve oranini hesaplar
def test_get_player_stats_summary():
    repo, service = make_service()
    service.define_achievement(make_story(achievement_id=1, points=50, chapter=2))
    service.define_achievement(make_skill(achievement_id=2, points=80, target=500))
    service.define_achievement(make_social(achievement_id=3, points=40, friends=3))
    service.define_achievement(make_time_attack(achievement_id=4, points=60, max_seconds=45))
    service.unlock_achievement(1, 2)
    service.unlock_achievement(4, 20)
    service.revoke_achievement(4)
    service.update_progress(10, 100, 10)
    stats = service.get_player_stats(10)
    assert stats["total"] == 4
    assert stats["unlocked"] == 2
    assert stats["in_progress"] == 1
    assert stats["revoked"] == 1
    assert stats["locked"] == 0
    assert stats["total_points"] == 90
    assert stats["total_rewards"] == 125
    assert stats["completion_rate"] == 50.0


# Basarimi olmayan oyuncunun istatistikleri sifirdir
def test_get_player_stats_empty_player():
    repo, service = make_service()
    stats = service.get_player_stats(999)
    assert stats["total"] == 0
    assert stats["completion_rate"] == 0.0


# ---------------------------------------------------------------
# 15. Gelismis SocialService ve LeaderboardService testleri
# ---------------------------------------------------------------

# are_friends ve get_friend_count arkadaslik durumunu dogru raporlar
def test_social_are_friends_and_count():
    social = SocialService()
    social.add_friend(1, 2)
    social.add_friend(1, 3)
    assert social.are_friends(1, 2) is True
    assert social.are_friends(2, 3) is False
    assert social.get_friend_count(1) == 2
    assert social.get_friend_count(99) == 0


# get_mutual_friends iki oyuncunun ortak arkadaslarini sirali dondurur
def test_social_get_mutual_friends():
    social = SocialService()
    social.add_friend(1, 2)
    social.add_friend(1, 3)
    social.add_friend(4, 2)
    social.add_friend(4, 3)
    social.add_friend(4, 5)
    assert social.get_mutual_friends(1, 4) == [2, 3]


# suggest_friends ortak arkadas sayisi en cok olandan baslayarak oneri verir
def test_social_suggest_friends_ranked_by_mutual_count():
    social = SocialService()
    social.add_friend(1, 2)
    social.add_friend(1, 3)
    social.add_friend(2, 4)
    social.add_friend(3, 4)
    social.add_friend(2, 5)
    assert social.suggest_friends(1) == [4, 5]


# get_game_leaderboard sadece ilgili oyundaki puanlari siralar
def test_game_leaderboard_filters_by_game():
    repo, service = make_service()
    board = LeaderboardService(service, repo)
    service.define_achievement(make_story(achievement_id=1, player_id=10, game_id=100, points=50))
    service.define_achievement(make_story(achievement_id=2, player_id=10, game_id=200, points=200))
    service.define_achievement(make_story(achievement_id=3, player_id=20, game_id=100, points=80))
    service.unlock_achievement(1, 5)
    service.unlock_achievement(2, 5)
    service.unlock_achievement(3, 5)
    assert board.get_game_leaderboard(100) == [(20, 80), (10, 50)]
    assert board.get_game_leaderboard(200) == [(10, 200)]


# get_friends_leaderboard sadece oyuncu ve arkadaslarini icerir
def test_friends_leaderboard_includes_only_player_and_friends():
    repo, service = make_service()
    social = SocialService()
    board = LeaderboardService(service, repo)
    service.define_achievement(make_story(achievement_id=1, player_id=10, points=50))
    service.define_achievement(make_story(achievement_id=2, player_id=20, points=90))
    service.define_achievement(make_story(achievement_id=3, player_id=30, points=150))
    service.unlock_achievement(1, 5)
    service.unlock_achievement(2, 5)
    service.unlock_achievement(3, 5)
    social.add_friend(10, 20)
    assert board.get_friends_leaderboard(10, social) == [(20, 90), (10, 50)]


# get_player_rank oyuncunun siralamasini dondurur, yoksa None verir
def test_leaderboard_get_player_rank():
    repo, service = make_service()
    board = LeaderboardService(service, repo)
    service.define_achievement(make_story(achievement_id=1, player_id=10, points=50))
    service.define_achievement(make_story(achievement_id=2, player_id=20, points=100))
    service.unlock_achievement(1, 5)
    service.unlock_achievement(2, 5)
    assert board.get_player_rank(20) == 1
    assert board.get_player_rank(10) == 2
    assert board.get_player_rank(999) is None