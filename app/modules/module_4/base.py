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
    def __init__(self, achievement_id, player_id, game_id, points):
        self.achievement_id = achievement_id
        self.player_id = player_id
        self.game_id = game_id
        self.points = points
        self._status = AchievementStatus.LOCKED

    #Puani dondurur
    @property
    def points(self):
        return self._points

    #Puani kontrol eder
    @points.setter
    def points(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError("Puan sayi olmalidir")
        if value < 0:
            raise ValueError("Puan negatif olamaz")
            
        self._points = value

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

    @abstractmethod
    def calculate_rewards(self):
        pass

    @abstractmethod
    def check_unlock_condition(self, progress):
        pass

    #kapali olan basarimlari acar basarim acik ise hata dondurur
    def unlock(self):
        if self._status == AchievementStatus.UNLOCKED:
            raise InvalidStatusTransitionError("Basarim zaten acik.")
        self._status = AchievementStatus.UNLOCKED

    # unlock'un yaptiginin tersini yapip farkli bir hata dondurur
    def revoke(self):
        if  self._status == AchievementStatus.UNLOCKED:
            self._status = AchievementStatus.REVOKED
        else:
            raise InvalidStatusTransitionError("sadece acik basarim geri alinabilir.")
