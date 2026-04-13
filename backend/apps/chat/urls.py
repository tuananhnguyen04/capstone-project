from django.urls import path
from .views import ChatHistoryView, SendMessageView, SaveChatPairView, ClearHistoryView

urlpatterns = [
    path('history/', ChatHistoryView.as_view(), name='chat-history'),
    path('send/', SendMessageView.as_view(), name='send-message'),
    path('save/', SaveChatPairView.as_view(), name='save-chat-pair'),  # [FIX #1] New endpoint
    path('clear/', ClearHistoryView.as_view(), name='clear-history'),
]
