from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes

from .models import ChatSession, Message, EmailVerification
from .serializers import RegisterSerializer, ChatSessionSerializer, MessageSerializer, MessageCreateSerializer
from .auth_utils import create_email_verification, build_verify_url
from .tasks import enqueue_email
from . import rag

class AllowAnyForRegister(permissions.AllowAny):
    pass

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAnyForRegister] #Allow for without email verify

    def perform_create(self, serializer):
        user = serializer.save()
        token = create_email_verification(user)
        verify_url = build_verify_url(token)
        enqueue_email(user.email, verify_url)  # background task

#Optional email verification step
class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]
    def get(self, request):
        token = request.query_params.get('token')
        try:
            ev = EmailVerification.objects.get(token=token, used=False)
        except EmailVerification.DoesNotExist:
            return Response({"detail":"Invalid or used token"}, status=400)
        ev.used = True
        ev.save()
        user = ev.user
        user.is_active = True
        user.save()
        return Response({"detail":"Email verified"})

class ChatSessionListCreate(generics.ListCreateAPIView):
    serializer_class = ChatSessionSerializer

    def get_queryset(self):
        return ChatSession.objects.filter(user=self.request.user).order_by('-updated_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class MessageList(generics.ListAPIView):
    serializer_class = MessageSerializer
    def get_queryset(self):
        session_id = self.kwargs['pk']
        return Message.objects.filter(session_id=session_id, session__user=self.request.user).order_by('created_at')

class SendMessageView(APIView):
    def post(self, request, pk):
        session = ChatSession.objects.filter(id=pk, user=request.user).first()
        if not session:
            return Response({"detail":"Not found"}, status=404)
        ser = MessageCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user_msg = ser.validated_data['content']
        with transaction.atomic():
            Message.objects.create(session=session, role='user', content=user_msg)
            retrieved = rag.retrieve(user_msg)
            answer = rag.generate_answer(user_msg, retrieved)
            Message.objects.create(session=session, role='assistant', content=answer)
            session.save()  # updates updated_at
        payload = {
            'answer': answer,
            'retrieved': [{'title': r['title'], 'source': r.get('source'), 'chunk': r['chunk']} for r in retrieved]
        }
        return Response(payload)
    
    
