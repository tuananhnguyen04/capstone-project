from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from apps.quiz.models import QuizSubmission
from apps.subjects.models import Subject
from .models import LearningPath, LearningPathItem, LearningProgress
from .serializers import (
    RegisterSerializer, LoginSerializer, CustomUserSerializer, 
    LearningPathSerializer, PasswordResetSerializer, ResetPasswordConfirmSerializer
)
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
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
            idinfo = id_token.verify_oauth2_token(token, requests.Request(), client_id)
            email = idinfo.get('email')
            if not email:
                return Response({"error": "Google không cung cấp email"}, status=status.HTTP_400_BAD_REQUEST)

            User = get_user_model()
            base_username = email.split('@')[0]
            username = base_username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user, created = User.objects.get_or_create(email=email, defaults={
                'username': username,
                'role': 'USER',
                'full_name': idinfo.get('name', ''),
                'avatar_url': idinfo.get('picture', ''),
            })

            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "Đăng nhập Google thành công!",
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
                "user": CustomUserSerializer(user).data
            }, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({"error": f"Token Google không hợp lệ: {str(e)}"}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return Response({"error": f"Lỗi hệ thống khi đăng nhập Google: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ForgotPasswordView(generics.GenericAPIView):
    serializer_class = PasswordResetSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        User = get_user_model()
        user = User.objects.filter(email=email).first()

        if user:
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            # Thay đổi URL này thành URL frontend của bạn
            reset_url = f"http://localhost:4200/reset-password?uid={uid}&token={token}"
            
            subject = "Đặt lại mật khẩu cho EduTutor"
            message = f"Xin chào {user.username},\n\nBạn đã yêu cầu đặt lại mật khẩu. Vui lòng nhấp vào liên kết dưới đây để thực hiện:\n{reset_url}\n\nNếu bạn không yêu cầu điều này, vui lòng bỏ qua email này."
            
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email])
            
        return Response({"message": "Nếu email tồn tại trong hệ thống, chúng tôi đã gửi hướng dẫn đặt lại mật khẩu."}, status=status.HTTP_200_OK)

class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordConfirmSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        uidb64 = serializer.validated_data['uidb64']
        token = serializer.validated_data['token']
        password = serializer.validated_data['password']
        
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            User = get_user_model()
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None
            
        if user is not None and default_token_generator.check_token(user, token):
            user.set_password(password)
            user.save()
            return Response({"message": "Đặt lại mật khẩu thành công!"}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Liên kết đặt lại mật khẩu không hợp lệ hoặc đã hết hạn."}, status=status.HTTP_400_BAD_REQUEST)

class UserRoleView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CustomUserSerializer
    def get_object(self):
        return self.request.user

class UpdateProfileView(APIView):
    """API cập nhật hồ sơ người dùng đầy đủ"""
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        user = request.user
        data = request.data
        errors = {}

        # Họ và tên
        if 'full_name' in data:
            user.full_name = data['full_name']
            parts = str(data['full_name']).strip().split(' ', 1)
            user.last_name = parts[0]
            user.first_name = parts[1] if len(parts) > 1 else ''

        # Username (kiểm tra trùng)
        if 'username' in data and data['username'] != user.username:
            User = get_user_model()
            if User.objects.filter(username=data['username']).exclude(pk=user.pk).exists():
                errors['username'] = 'Tên đăng nhập này đã tồn tại.'
            else:
                user.username = data['username']

        # Email (kiểm tra trùng)
        if 'email' in data and data['email'] != user.email:
            User = get_user_model()
            if User.objects.filter(email=data['email']).exclude(pk=user.pk).exists():
                errors['email'] = 'Email này đã được sử dụng.'
            else:
                user.email = data['email']

        if errors:
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)

        # Các trường khác
        if 'avatar_url' in data:
            user.avatar_url = data['avatar_url']
        if 'bio' in data:
            user.bio = data['bio']
        if 'date_of_birth' in data:
            user.date_of_birth = data['date_of_birth'] or None
        if 'grade_level' in data:
            try:
                user.grade_level = int(data['grade_level'])
            except (ValueError, TypeError):
                pass

        user.save()
        return Response(CustomUserSerializer(user).data, status=status.HTTP_200_OK)

class PublicProfileView(APIView):
    """API xem profile công khai theo username"""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, username):
        User = get_user_model()
        user = User.objects.filter(username=username).first()
        if not user:
            return Response({'error': 'Người dùng không tồn tại'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomUserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)

class LogoutView(APIView):
    """Blacklist refresh token khi đăng xuất"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get('refresh_token')
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass  # Token đã hết hạn hoặc không hợp lệ, vẫn cho logout
        return Response({'message': 'Đăng xuất thành công'}, status=status.HTTP_200_OK)


class UserProgressView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    def get(self, request):
        student_id = request.query_params.get('student_id')
        subject_name = request.query_params.get('subject')
        if not student_id:
            return Response({"error": "Vui lòng cung cấp mã học sinh (student_id)"}, status=status.HTTP_400_BAD_REQUEST)
        submissions = QuizSubmission.objects.filter(user_id=student_id)
        if subject_name:
            submissions = submissions.filter(quiz__subject__name__icontains=subject_name)
        stats = submissions.aggregate(avg_score=Avg('score'), total_quizzes=Count('id'))
        return Response({
            "progress": {
                "average_score": float(stats.get('avg_score') or 0),
                "total_quizzes": stats.get('total_quizzes') or 0,
                "weak_topics": [] 
            }
        }, status=status.HTTP_200_OK)

# ─── Learning Path APIs ───────────────────────────────────────────────────────

class LearningPathListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        subject_id = request.query_params.get('subject_id')
        qs = LearningPath.objects.filter(user=request.user).exclude(status='PENDING').prefetch_related('items__lesson', 'items__quiz')
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        serializer = LearningPathSerializer(qs, many=True, context={'request': request})
        return Response(serializer.data)

class LearningPathDetailView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        path = get_object_or_404(LearningPath.objects.filter(user=request.user), id=pk)
        serializer = LearningPathSerializer(path, context={'request': request})
        return Response(serializer.data)

class LearningPathItemCompleteView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, pk):
        item = get_object_or_404(LearningPathItem, pk=pk)
        if item.learning_path.user != request.user:
            return Response({"error": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        
        progress, _ = LearningProgress.objects.get_or_create(user=request.user, learning_path_item=item)
        progress.status = 'COMPLETED'
        progress.completed_at = timezone.now()
        progress.save()

        next_item = LearningPathItem.objects.filter(learning_path=item.learning_path, order_num=item.order_num + 1).first()
        if next_item:
            next_item.is_unlocked = True
            next_item.save()

        return Response({"status": "ok", "next_item_id": next_item.id if next_item else None})

class LearningProgressStartView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, pk):
        item = get_object_or_404(LearningPathItem, pk=pk)
        if item.learning_path.user != request.user:
            return Response({"error": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        if not item.is_unlocked:
            return Response({"error": "Locked"}, status=status.HTTP_400_BAD_REQUEST)

        progress, _ = LearningProgress.objects.get_or_create(user=request.user, learning_path_item=item)
        if progress.status == 'NOT_STARTED':
            progress.status = 'IN_PROGRESS'
            progress.save()
        return Response({"status": "ok", "progress": progress.status})
