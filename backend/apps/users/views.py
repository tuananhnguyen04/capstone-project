from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.db.models import Avg, Count
from apps.quiz.models import QuizSubmission
from apps.subjects.models import Subject
from .serializers import RegisterSerializer, LoginSerializer, CustomUserSerializer
from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
import os
from django.conf import settings
from google.oauth2 import id_token
from google.auth.transport import requests

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Tạo token tự động khi đăng ký
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "message": "Tạo tài khoản thành công!",
            "user": CustomUserSerializer(user).data,
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh)
        }, status=status.HTTP_201_CREATED)

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        
        # Custom_User sử dụng email làm định danh đăng nhập nên cần query username
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user_obj = User.objects.filter(email=email).first()
        
        if user_obj:
            user = authenticate(username=user_obj.username, password=password)
        else:
            user = None

        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "Đăng nhập thành công!",
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
                "user": CustomUserSerializer(user).data
            }, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Email hoặc mật khẩu không chính xác."}, status=status.HTTP_401_UNAUTHORIZED)

class GoogleLoginView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token = request.data.get('idToken')
        if not token:
            return Response({"error": "Không tìm thấy token của Google"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            client_id = settings.GOOGLE_CLIENT_ID
            print(f"DEBUG: Verifying token with client_id: {client_id}", flush=True)
            idinfo = id_token.verify_oauth2_token(token, requests.Request(), client_id)

            email = idinfo.get('email')
            if not email:
                return Response({"error": "Google không cung cấp email"}, status=status.HTTP_400_BAD_REQUEST)

            first_name = idinfo.get('given_name', '')
            last_name = idinfo.get('family_name', '')
            full_name = idinfo.get('name', f"{first_name} {last_name}".strip())
            avatar_url = idinfo.get('picture', '')

            User = get_user_model()
            # Tạo username unique: nếu 'nguyenvana' đã tồn tại thì thử 'nguyenvana1', 'nguyenvana2', ...
            base_username = email.split('@')[0]
            username = base_username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user, created = User.objects.get_or_create(email=email, defaults={
                'username': username,
                'first_name': first_name,
                'last_name': last_name,
                'full_name': full_name,
                'avatar_url': avatar_url,
                'role': 'USER', # Cố định USER cho đăng nhập Google
            })

            # Cập nhật ảnh đại diện và tên nếu user đã tồn tại nhưng đổi thông tin trên Google
            if not created:
                update_fields = []
                if avatar_url and user.avatar_url != avatar_url:
                    user.avatar_url = avatar_url
                    update_fields.append('avatar_url')
                if full_name and not user.full_name:
                    user.full_name = full_name
                    update_fields.append('full_name')
                if update_fields:
                    user.save(update_fields=update_fields)

            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "Đăng nhập Google thành công!",
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
                "user": CustomUserSerializer(user).data
            }, status=status.HTTP_200_OK)

        except ValueError as e:
            print(f"DEBUG: Google Token Verification Failed: {str(e)}", flush=True)
            return Response({"error": "Token Google không hợp lệ", "detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)

class UserRoleView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CustomUserSerializer
    
    def get_object(self):
        return self.request.user

class UserProgressView(generics.GenericAPIView):
    permission_classes = [AllowAny] # Để AI Service có thể gọi mà không cần token phức tạp trong giai đoạn dev (hoặc dùng token internal)
    
    def get(self, request):
        student_id = request.query_params.get('student_id')
        subject_name = request.query_params.get('subject')
        
        if not student_id:
            return Response({"error": "Vui lòng cung cấp mã học sinh (student_id)"}, status=status.HTTP_400_BAD_REQUEST)
            
        # Lấy tất cả submissions của học sinh
        submissions = QuizSubmission.objects.filter(user_id=student_id)
        
        if subject_name:
            submissions = submissions.filter(quiz__subject__name__icontains=subject_name)
            
        stats = submissions.aggregate(
            avg_score=Avg('score'),
            total_quizzes=Count('id')
        )
        
        avg_score = stats.get('avg_score') or 0
        total_quizzes = stats.get('total_quizzes') or 0
        
        # Tìm các chủ đề yếu (Môn học có điểm trung bình < 5.0)
        # Ở đây ta group theo Subject
        weak_topics = []
        if total_quizzes > 0:
            subject_stats = submissions.values('quiz__subject__name').annotate(
                subj_avg=Avg('score')
            ).filter(subj_avg__lt=5.0)
            
            weak_topics = [item['quiz__subject__name'] for item in subject_stats]
            
        return Response({
            "progress": {
                "average_score": float(avg_score),
                "total_quizzes": total_quizzes,
                "weak_topics": weak_topics
            }
        }, status=status.HTTP_200_OK)
