#Hataların ana classı
class AchievementError(Exception):
    pass
# Geçersiz başarım durum geçişi yapıldığında fırlatılan hata
class InvalidStatusTransitionError(AchievementError):
    pass
#Olmayan bir achievementı çağırınca gelen hata
class AchievementNotFoundError(AchievementError):
    pass
#Aynı achievementı 2. defa tamamlamaya çalışınca gelen hata
class DuplicateAchievementError(AchievementError):
    pass
#Arkadaşlık ile alakalı durumlarda gelen hata
class FriendError(AchievementError):
    pass