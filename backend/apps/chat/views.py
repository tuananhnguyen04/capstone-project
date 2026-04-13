from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import IntegrityError
from .models import Message
from .serializers import MessageSerializer
from apps.subjects.models import Subject


class ChatHistoryView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        subject_id = self.request.query_params.get('subject_id')
        if subject_id:
            return Message.objects.filter(user=user, subject_id=subject_id).order_by('created_at')
        return Message.objects.filter(user=user).order_by('created_at')


class SendMessageView(generics.CreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SaveChatPairView(APIView):
    """
    [FIX #1] Lưu một cặp (câu hỏi + câu trả lời) vào DB sau khi AI stream xong.
    POST /api/chat/save/
    Body: { "subject": 1, "user_message": "...", "ai_response": "..." }
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        subject_id = request.data.get('subject')
        user_message = request.data.get('user_message', '').strip()
        ai_response = request.data.get('ai_response', '').strip()

        if not user_message or not ai_response:
            return Response(
                {"error": "user_message và ai_response không được để trống."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate subject tồn tại
        subject_obj = None
        if subject_id:
            try:
                subject_obj = Subject.objects.get(pk=subject_id)
            except Subject.DoesNotExist:
                pass  # Vẫn lưu message mà không có subject

        try:
            Message.objects.create(
                user=request.user,
                subject=subject_obj,
                role='user',
                content=user_message
            )
            Message.objects.create(
                user=request.user,
                subject=subject_obj,
                role='assistant',
                content=ai_response
            )
        except IntegrityError as e:
            return Response({"error": f"Lỗi lưu dữ liệu: {e}"}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"status": "saved"}, status=status.HTTP_201_CREATED)


class ClearHistoryView(APIView):
    """
    Xóa toàn bộ lịch sử chat của user với một subject cụ thể.
    POST /api/chat/clear/
    Body: { "subject_id": 1 }
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        subject_id = request.data.get('subject_id')
        if not subject_id:
            return Response(
                {"error": "subject_id là bắt buộc."},
                status=status.HTTP_400_BAD_REQUEST
            )

        deleted_count, _ = Message.objects.filter(
            user=request.user,
            subject_id=subject_id
        ).delete()

        return Response({
            "status": "cleared",
            "deleted_count": deleted_count
        }, status=status.HTTP_200_OK)
