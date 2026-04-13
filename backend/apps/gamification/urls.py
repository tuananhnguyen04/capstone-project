from django.urls import path
from .views import DailyQuestView, SubmitQuestView, LeaderboardView, UserBadgesView

urlpatterns = [
    path('daily-quest/', DailyQuestView.as_view(), name='daily-quest'),
    path('submit-quest/', SubmitQuestView.as_view(), name='submit-quest'),
    path('leaderboard/', LeaderboardView.as_view(), name='leaderboard'),
    path('badges/', UserBadgesView.as_view(), name='user-badges'),
]
