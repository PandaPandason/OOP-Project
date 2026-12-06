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
    AchievementService,
    SkillAchievement,
    SocialAchievement,
    StoryAchievement,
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
