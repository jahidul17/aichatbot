from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, VerifyEmailView, ChatSessionListCreate, MessageList, SendMessageView

urlpatterns = [
    path('auth/register', RegisterView.as_view(), name='register'),
    path('auth/verify', VerifyEmailView.as_view(), name='verify'),
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('chats/', ChatSessionListCreate.as_view(), name='chats'),
    path('chats/<int:pk>/messages/', MessageList.as_view(), name='messages'),
    path('chats/<int:pk>/messages/send', SendMessageView.as_view(), name='send_message'),
]