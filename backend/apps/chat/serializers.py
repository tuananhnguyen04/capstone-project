from rest_framework import serializers
from .models import Message, ChatThread

class ChatThreadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatThread
        fields = ['id', 'user', 'subject', 'title', 'created_at', 'updated_at']
        read_only_fields = ['user', 'created_at', 'updated_at']

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'thread', 'user', 'role', 'content', 'source_metadata', 'created_at']
        read_only_fields = ['user', 'created_at']
