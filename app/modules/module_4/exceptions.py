class AchievementError(Exception):
    pass
class InvalidStatusTransitionError(AchievementError):
    pass

class AchievementNotFoundError(AchievementError):
    pass

class DuplicateAchievementError(AchievementError):
    pass

class FriendError(AchievementError):
    pass