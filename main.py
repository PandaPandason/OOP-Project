import json
import sys
from pathlib import Path

try:
    from app.modules.module_1.exceptions import InvalidGameStateError
    from app.modules.module_1.implementations import (
        CatalogService,
        MultiplayerGame,
        SinglePlayerGame,
        StrategyGame,
        VirtualRealityGame,
    )
    from app.modules.module_1.repository import GameRepository
    HAS_MODULE_1 = True
except ImportError:
    HAS_MODULE_1 = False
    InvalidGameStateError = Exception

try:
    from app.modules.module_4.exceptions import AchievementError
    from app.modules.module_4.implementations import (
        AchievementService,
        HiddenAchievement,
        LeaderboardService,
        SkillAchievement,
        SocialAchievement,
        SocialService,
        StoryAchievement,
        TimeAttackAchievement,
    )
    from app.modules.module_4.repository import AchievementRepository
    HAS_MODULE_4 = True
except ImportError:
    HAS_MODULE_4 = False


# Katalog JSON dosyasini okur ve oyun listesini dondurur
def load_catalog_json(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("Katalog JSON verisi liste formatinda olmalidir.")
    return data


# Oyun kaydinin yayinda (published) olup olmadigini kontrol eder
def is_game_published(game):
    return game.get("status") == "published"


# Modul 1 ile ornek oyun katalogunu hazirlar, yayinlar ve oynatir
def build_sample_catalog():
    repo = GameRepository()
    catalog = CatalogService(repo)
    catalog.oyun_ekle(SinglePlayerGame(100, "Yildiz Yolculugu", "RPG", 1, 3))
    catalog.oyun_ekle(MultiplayerGame(200, "Arena Efsaneleri", "Aksiyon", 1, 4))
    catalog.oyun_ekle(VirtualRealityGame(300, "Sanal Evren VR", "Simulasyon", 2, "Meta Quest 3"))
    catalog.oyun_ekle(StrategyGame(400, "Eski Imparatorluk", "Strateji", 1, 32))
    catalog.oyunu_yayinla(100)
    catalog.oyunu_yayinla(200)
    catalog.oyunu_bakima_al(300)
    catalog.oyunu_kaldir(400)
    catalog.oyun_oynat(100)
    catalog.oyun_oynat(200)
    return repo, catalog


# Yayindaki katalog oyunlari icin Modul 4 basarimlarini tanimlar
def define_achievements_for_games(games, service, player_ids):
    next_id = 1
    for game in games:
        game_id = game["game_id"]
        title = game["title"]
        if not is_game_published(game):
            print(f"Atlandi -> #{game_id} {title} (durum: {game.get('status')})")
            continue
        for player_id in player_ids:
            if game.get("tur") == "singleplayer":
                chapter = game.get("chapter_count", 1)
                service.define_achievement(
                    StoryAchievement(next_id, player_id, game_id, 50, chapter, f"{title} Hikaye")
                )
                next_id += 1
                service.define_achievement(
                    TimeAttackAchievement(next_id, player_id, game_id, 60, 45, f"{title} Hiz")
                )
                next_id += 1
            else:
                service.define_achievement(
                    SkillAchievement(next_id, player_id, game_id, 80, 500, f"{title} Skor")
                )
                next_id += 1
                service.define_achievement(
                    SocialAchievement(next_id, player_id, game_id, 40, 2, f"{title} Ekip")
                )
                next_id += 1
                service.define_achievement(
                    HiddenAchievement(next_id, player_id, game_id, 70, f"{title} Gizli", 500)
                )
                next_id += 1
        print(f"Tanimlandi -> #{game_id} {title} (yayinda)")


# Yalnizca yayindaki oyunlar icin basarim ilerlemesini gunceller
def update_progress_for_published_game(catalog_by_id, service, player_id, game_id, progress):
    game = catalog_by_id.get(game_id)
    if game is None:
        raise AchievementError(f"Oyun katalogda bulunamadi: #{game_id}")
    if not is_game_published(game):
        raise AchievementError(
            f"Yayinda olmayan oyun icin basarim guncellenemez: {game['title']} ({game['status']})"
        )
    return service.update_progress(player_id, game_id, progress)


# Verilen katalog kayitlariyla Modul 4 basarim ve liderlik senaryosunu calistirir
def run_achievement_integration(games, catalog_service=None):
    catalog_by_id = {game["game_id"]: game for game in games}
    published_games = [game for game in games if is_game_published(game)]
    print(f"Toplam oyun: {len(games)} | Yayinda: {len(published_games)}")

    repo = AchievementRepository()
    service = AchievementService(repo)
    social = SocialService()
    board = LeaderboardService(service, repo)

    print("\n=== 1. Yayindaki Oyunlara Basarim Tanimlama ===")
    define_achievements_for_games(games, service, [10, 20])

    print("\n=== 2. Yayindaki Oyunlarda Oynama ve Ilerleme Guncelleme ===")
    for game in published_games:
        gid = game["game_id"]
        if catalog_service is not None:
            oyun = catalog_service.oyun_oynat(gid)
            game["play_count"] = oyun.play_count
        progress_10 = game.get("chapter_count", 500)
        opened_10 = update_progress_for_published_game(catalog_by_id, service, 10, gid, progress_10)
        opened_20 = update_progress_for_published_game(catalog_by_id, service, 20, gid, 1)
        print(f"#{gid} {game['title']} -> Oyuncu 10 acilan: {[a.get_display_title() for a in opened_10]}")
        print(f"#{gid} {game['title']} -> Oyuncu 20 acilan: {[a.get_display_title() for a in opened_20]}")

    print("\n=== 3. Yayinda Olmayan Oyun Kontrolu ===")
    for game in games:
        if not is_game_published(game):
            try:
                if catalog_service is not None:
                    catalog_service.oyun_oynat(game["game_id"])
                update_progress_for_published_game(catalog_by_id, service, 10, game["game_id"], 10)
            except (AchievementError, InvalidGameStateError) as error:
                print("Engellendi ->", error)

    print("\n=== 4. Birlesik Oyun ve Liderlik Raporu ===")
    social.add_friend(10, 20)
    for game in published_games:
        gid = game["game_id"]
        print(
            f"#{gid} {game['title']} (oynanma: {game.get('play_count', 0)}) -> "
            f"Liderlik: {board.get_game_leaderboard(gid)}"
        )
    print("Genel liderlik tablosu:", board.get_leaderboard())
    print("Oyuncu 10 arkadas liderlik tablosu:", board.get_friends_leaderboard(10, social))
    print("Oyuncu 10 istatistikleri:", service.get_player_stats(10))


# Yalnizca Modul 1 bulundugunda katalog senaryosunu calistirip JSON disari aktarir
def run_module_1_only(export_path):
    print("=== Modul 1 (Katalog) Senaryosu ===")
    repo, catalog = build_sample_catalog()
    print("Katalog istatistikleri:", catalog.katalog_istatistikleri())
    print("En cok oynananlar:")
    for satir in catalog.en_cok_oynananlar_raporu(limit=3):
        print(" -", satir)
    try:
        catalog.oyun_oynat(300)
    except InvalidGameStateError as error:
        print("Bakimdaki oyun engellendi ->", error)
    count = catalog.katalog_yedekle(str(export_path))
    print(f"Entegrasyon icin {count} oyun JSON olarak kaydedildi: {export_path}")


# Bulunan modullere gore canli veya JSON tabanli entegrasyonu baslatir
def main():
    base_dir = Path(__file__).resolve().parent
    cli_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None

    if HAS_MODULE_1 and HAS_MODULE_4:
        print("=== Canli Entegrasyon: Modul 1 (Katalog) + Modul 4 (Basarim) ===")
        repo, catalog = build_sample_catalog()
        games = [oyun.sozluk_yap() for oyun in repo.tumunu_getir()]
        run_achievement_integration(games, catalog_service=catalog)
    elif HAS_MODULE_1:
        export_path = cli_path or (base_dir / "katalog.json")
        run_module_1_only(export_path)
    elif HAS_MODULE_4:
        default_json = base_dir / "katalog.json"
        if not default_json.exists():
            default_json = base_dir / "catalog_sample.json"
        catalog_path = cli_path or default_json
        print(f"=== JSON Entegrasyonu: Modul 4 (Katalog: {catalog_path}) ===")
        games = load_catalog_json(catalog_path)
        run_achievement_integration(games)
    else:
        raise RuntimeError("Calistirilacak modul bulunamadi (module_1 veya module_4 gerekli).")


if __name__ == "__main__":
    main()
