import json
from .base import AchievementStatus
from .exceptions import AchievementError, AchievementNotFoundError, DuplicateAchievementError


# Basarim nesnelerini bellek ve JSON uzerinde yoneten depo sinifi
class AchievementRepository:

    # Bos basarim deposu olusturur
    def __init__(self):
        self._items = {}

    # Yeni bir basarimi ID tekilligi kontroluyle depoya ekler
    def add(self, achievement):
        if achievement.achievement_id in self._items:
            raise DuplicateAchievementError("Bu basarim zaten kayitli.")
        self._items[achievement.achievement_id] = achievement

    # Verilen ID'ye sahip basarimi depodan siler
    def remove(self, achievement_id):
        self.find_by_id(achievement_id)
        del self._items[achievement_id]

    # Verilen ID'ye sahip basarimi dondurur, yoksa hata firlatir
    def find_by_id(self, achievement_id):
        if achievement_id not in self._items:
            raise AchievementNotFoundError("Boyle bir basarim yok.")
        return self._items[achievement_id]

    # Belirli bir oyuncuya ait basarimlari listeler
    def filter_by_player(self, player_id):
        return [x for x in self._items.values() if x.player_id == player_id]

    # Belirli bir oyuna ait basarimlari listeler
    def filter_by_game(self, game_id):
        return [x for x in self._items.values() if x.game_id == game_id]

    # Belirli bir durumdaki basarimlari listeler
    def filter_by_status(self, status):
        if not isinstance(status, AchievementStatus):
            raise TypeError("Durum AchievementStatus tipinde olmalidir.")
        return [x for x in self._items.values() if x.status == status]

    # Belirli bir basarim alt sinifina ait kayitlari listeler
    def filter_by_type(self, achievement_type):
        if not isinstance(achievement_type, type):
            raise TypeError("Gecerli bir basarim sinifi verilmelidir.")
        return [x for x in self._items.values() if isinstance(x, achievement_type)]

    # Depodaki tum basarimlarin kopya listesini dondurur
    def get_all(self):
        return list(self._items.values())

    # Depodaki toplam basarim sayisini dondurur
    def count(self):
        return len(self._items)

    # Depodaki tum basarimlari JSON dosyasina kaydeder
    def save_to_json(self, file_path):
        rows = [item.to_dict() for item in self._items.values()]
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(rows, file, ensure_ascii=False, indent=2)

    # JSON dosyasindan basarimlari okuyup depoya yukler
    def load_from_json(self, file_path, class_map):
        with open(file_path, "r", encoding="utf-8") as file:
            rows = json.load(file)
        loaded = []
        for row in rows:
            data = dict(row)
            type_name = data.pop("type", None)
            status_value = data.pop("status", AchievementStatus.LOCKED.value)
            cls = class_map.get(type_name)
            if cls is None:
                raise AchievementError(f"Bilinmeyen basarim turu: {type_name}")
            achievement = cls.from_dict(data)
            achievement.status = AchievementStatus(status_value)
            self.add(achievement)
            loaded.append(achievement)
        return loaded
