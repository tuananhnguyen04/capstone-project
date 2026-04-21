from datetime import date, timedelta
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import DailyQuest, Badge, UserBadge
from .serializers import DailyQuestSerializer, LeaderboardSerializer, UserBadgeSerializer
from django.contrib.auth import get_user_model

User = get_user_model()

class DailyQuestView(generics.GenericAPIView):
    serializer_class = DailyQuestSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            # Allow server-to-server calls for quest generation
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get(self, request):
        today = date.today()
        grade = request.user.grade_level
        quests = DailyQuest.objects.filter(date=today, grade_level=grade)
        
        if not quests.exists():
            # Fallback to the latest available quests
            latest_date = DailyQuest.objects.filter(grade_level=grade).order_by('-date').values_list('date', flat=True).first()
            if latest_date:
                quests = DailyQuest.objects.filter(date=latest_date, grade_level=grade)
            
        if not quests.exists():
            return Response({"error": "No quests found for your grade level."}, status=status.HTTP_404_NOT_FOUND)
            
        # Check completed quests for today
        completed_ids = request.user.completed_quests if request.user.last_quest_date == today else []
        
        serializer = self.get_serializer(quests, many=True)
        data = serializer.data
        for q in data:
            q['completed'] = q['id'] in completed_ids
            
        return Response(data)
    def post(self, request):
        # AI Service pushes new quests here
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            subject_id = request.data.get('subject')
            today = date.today()
            # Update or create for today and subject
            quest, created = DailyQuest.objects.update_or_create(
                date=today,
                subject_id=subject_id,
                grade_level=request.data.get('grade_level', 12),
                defaults=serializer.validated_data
            )
            return Response(self.get_serializer(quest).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class SubmitQuestView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        today = date.today()
        user = request.user
        
        quest_id = request.data.get('quest_id')
        answer = request.data.get('answer') # A, B, C, or D
        
        # Reset completed_quests list if it's a new day
        if user.last_quest_date != today:
            user.completed_quests = []
            
        if int(quest_id) in user.completed_quests:
            return Response({"error": "You have already completed this quest today!"}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            quest = DailyQuest.objects.get(id=quest_id)
        except DailyQuest.DoesNotExist:
            return Response({"error": "Quest not found"}, status=status.HTTP_404_NOT_FOUND)
            
        is_correct = quest.correct_answer.upper() == answer.upper()
        
        if is_correct:
            # Update points
            user.points += 10
            
            # Update completion tracking
            user.completed_quests.append(int(quest_id))
            
            # Update streak
            if user.last_quest_date == today - timedelta(days=1):
                # Only increment streak on the first quest of the day
                if len(user.completed_quests) == 1:
                    user.streak += 1
            elif user.last_quest_date != today:
                user.streak = 1
                
            user.last_quest_date = today
            
            # Update Rank
            if user.points >= 1000: user.rank = "Hiền Triết"
            elif user.points >= 500: user.rank = "Chiến Binh"
            elif user.points >= 100: user.rank = "Học Giả"
            else: user.rank = "Tập Sự"
            
            user.save()
            
            return Response({
                "status": "correct",
                "points_earned": 10,
                "current_points": user.points,
                "streak": user.streak,
                "rank": user.rank,
                "explanation": quest.explanation
            })
        else:
            return Response({
                "status": "incorrect",
                "explanation": quest.explanation
            })

class LeaderboardView(generics.ListAPIView):
    queryset = User.objects.order_by('-points')[:10]
    serializer_class = LeaderboardSerializer
    permission_classes = [permissions.IsAuthenticated]

class UserBadgesView(generics.ListAPIView):
    serializer_class = UserBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserBadge.objects.filter(user=self.request.user)
