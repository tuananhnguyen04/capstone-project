from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import RegisterSerializer, LoginSerializer, CustomUserSerializer
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Avg, Count
from apps.quiz.models import QuizSubmission
from apps.subjects.models import Subject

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

class UserRoleView(generics.RetrieveAPIView):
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
            return Response({"error": "student_id is required"}, status=status.HTTP_400_BAD_REQUEST)
            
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
