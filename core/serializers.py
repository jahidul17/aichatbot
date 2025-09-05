from django.contrib.auth.models import User
from rest_framework import serializers
from .models import ChatSession, Message

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username','email','password']

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        user.is_active = True  # Set to False if email verification is required
        user.save()
        return user

class ChatSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatSession
        fields = ['id','title','created_at','updated_at']

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id','role','content','created_at']

class MessageCreateSerializer(serializers.Serializer):
    content = serializers.CharField()
    
    