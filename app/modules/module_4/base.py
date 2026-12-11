from abc import ABC, abstractmethod
from enum import Enum
from .exceptions import InvalidStatusTransitionError

#Basarim durumlarini tanimliyor
class AchievementStatus(Enum):
    LOCKED = "locked"
    IN_PROGRESS = "in_progress"
    UNLOCKED = "unlocked"
    REVOKED = "revoked"

#basarim türlerinin ortak atasi
class AchievementBase(ABC):
    #ortak alanlari atar baslangic durumunu "LOCKED" yapar
    def __init__(self, achievement_id, player_id, game_id, points, title="Isimsiz basarim"):
        self.achievement_id = achievement_id
        self.player_id = player_id
        self.game_id = game_id
        self.points = points
        self.title = title
        self._status = AchievementStatus.LOCKED

    #Puani dondurur
    @property
    def points(self):
        return self._points

    #Puani kontrol eder
    @points.setter
    def points(self, value):
        if not self.is_valid_points(value):
            raise ValueError("Puan negatif olmayan bir sayi olmalidir")
        self._points = value

    #Basligi dondurur
    @property
    def title(self):
        return self._title

    #Baslik bos olmayan bir yazi olmalidir
    @title.setter
    def title(self, value):
        if not isinstance(value, str):
            raise TypeError("Baslik yazi olmalidir")
        if not value.strip():
            raise ValueError("Baslik bos olamaz")
        self._title = value

    #Ekranda gosterilecek basligi dondurur, alt siniflar degistirebilir
    def get_display_title(self):
        return self.title

    #statusu dondurur
    @property
    def status(self):
        return self._status

    #status'un gecerli olup olmadigini kontrol eder , gecerliyse degerini degistirir degilse hata dondurur
    @status.setter
    def status(self,value):
        if not isinstance(value, AchievementStatus):
            raise TypeError("Geçersiz durum")
            
        self._status = value

    #Basarimin odul puanini hesaplar (alt siniflar ezer)
    @abstractmethod
    def calculate_rewards(self):
        pass

    #Verilen ilerleme ile basarimin acilip acilmayacagini kontrol eder
    @abstractmethod
    def check_unlock_condition(self, progress):
        pass

    #kapali olan basarimlari acar basarim acik ise hata dondurur
    def unlock(self):
        if self._status == AchievementStatus.UNLOCKED:
            raise InvalidStatusTransitionError("Basarim zaten acik.")
        self._status = AchievementStatus.UNLOCKED

    #Acik basirimi geri alir, acik degilse hata firlatir
    def revoke(self):
        if  self._status == AchievementStatus.UNLOCKED:
            self._status = AchievementStatus.REVOKED
        else:
            raise InvalidStatusTransitionError("sadece acik basarim geri alinabilir.")

    #Basarim bilgilerini sozluk formatina cevirir
    def to_dict(self):
        return {
            "type": type(self).__name__,
            "achievement_id": self.achievement_id,
            "player_id": self.player_id,
            "game_id": self.game_id,
            "points": self.points,
            "title": self.title,
            "status": self.status.value,
        }

    #Basarimin okunabilir ozet metnini dondurur
    def get_summary(self):
        return f"[{self.status.value}] {self.get_display_title()} ({self.calculate_rewards()} odul)"

    #Sozluk verisinden ilgili basarim sinifinin nesnesini uretir
    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    #Sozluk listesinden toplu basarim nesnesi uretir
    @classmethod
    def from_dict_list(cls, rows):
        return [cls.from_dict(row) for row in rows]

    #Mevcut ilerlemenin hedefe gore yuzdesini hesaplar
    @staticmethod
    def calculate_percentage(current, target):
        if target <= 0:
            raise ValueError("Hedef 0 ya da negatif olamaz.")
        return min(current / target * 100, 100)

    #Puanin negatif olmayan gecerli bir sayi olup olmadigini kontrol eder
    @staticmethod
    def is_valid_points(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0