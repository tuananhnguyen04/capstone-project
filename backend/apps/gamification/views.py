from datetime import date, timedelta
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import DailyQuest, Badge, UserBadge, StoreItem, UserInventory
from .serializers import (
    DailyQuestSerializer, LeaderboardSerializer, UserBadgeSerializer,
    UserInventorySerializer, BadgeSerializer, StoreItemSerializer
)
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
        # Respect 'grade' param from frontend, fallback to user's profile grade
        grade = request.query_params.get('grade', request.user.grade_level)
        
        quests = DailyQuest.objects.filter(date=today, grade_level=grade).order_by('floor_level', '?')
        
        if not quests.exists():
            latest_date = DailyQuest.objects.filter(grade_level=grade).order_by('-date').values_list('date', flat=True).first()
            if latest_date:
                quests = DailyQuest.objects.filter(date=latest_date, grade_level=grade).order_by('floor_level', '?')
            
        if not quests.exists():
            return Response({"error": f"Không có câu hỏi cho khối {grade}."}, status=status.HTTP_404_NOT_FOUND)
            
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
            today = date.today()
            # Identify uniquely by date, grade, floor, and title (for variants)
            quest, created = DailyQuest.objects.update_or_create(
                date=today,
                grade_level=request.data.get('grade_level', 12),
                floor_level=request.data.get('floor_level', 1),
                title=request.data.get('title'),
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
            if quest.floor_level > 1:
                completed_today_ids = user.completed_quests if user.last_quest_date == today else []
                # Find the floor level of the previously completed quests today
                completed_floors = DailyQuest.objects.filter(id__in=completed_today_ids, date=today).values_list('floor_level', flat=True)
                
                if (quest.floor_level - 1) not in completed_floors:
                    return Response({"error": f"Bạn phải hoàn thành Tầng {quest.floor_level - 1} trước!"}, status=status.HTTP_400_BAD_REQUEST)

            # Scaling rewards based on floor
            xp_reward = 10 + (quest.floor_level * 2)
            gem_reward = 5 + quest.floor_level
            
            # Floor 10 Bonus
            if quest.floor_level == 10:
                gem_reward += 50
                bonus_msg = "🏆 PHÁ ĐẢO THÁP TRI THỨC! +50 Gems Bonus!"
            else:
                bonus_msg = None

            user.total_xp += xp_reward
            user.gems += gem_reward
            
            # Update completion tracking with full re-assignment for JSONField persistence
            if user.last_quest_date != today:
                user.completed_quests = [int(quest_id)]
            else:
                # Re-assign to ensure Django detects the change in JSONField
                current_completed = list(user.completed_quests)
                if int(quest_id) not in current_completed:
                    current_completed.append(int(quest_id))
                user.completed_quests = current_completed
            
            # Sync user's grade level with the quest they just conquered
            user.grade_level = quest.grade_level
            
            # ─────────────────────────────────────────────────
            # STREAK ENGINE
            # ─────────────────────────────────────────────────
            if user.last_quest_date == today - timedelta(days=1):
                if len(user.completed_quests) == 1:
                    user.current_streak += 1
            elif user.last_quest_date == today:
                pass
            else:
                freeze_item = UserInventory.objects.filter(user=user, item__item_type='STREAK_FREEZE', quantity__gt=0).first()
                if freeze_item:
                    freeze_item.quantity -= 1
                    freeze_item.save()
                    user.current_streak += 1
                else:
                    user.current_streak = 1
            
            if user.current_streak > user.max_streak:
                user.max_streak = user.current_streak
            
            user.last_quest_date = today
            
            # Update Rank using centralized logic
            user.update_rank(commit=False)
            
            user.save()
            
            return Response({
                "status": "correct",
                "xp_earned": xp_reward,
                "gems_earned": gem_reward,
                "current_xp": user.total_xp,
                "current_gems": user.gems,
                "streak": user.current_streak,
                "rank": user.rank,
                "floor": quest.floor_level,
                "bonus_message": bonus_msg,
                "explanation": quest.explanation
            })
        else:
            return Response({
                "status": "incorrect",
                "explanation": quest.explanation
            })

class LeaderboardView(generics.ListAPIView):
    serializer_class = LeaderboardSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        grade = self.request.query_params.get('grade')
        if grade:
            return User.objects.filter(grade_level=grade).order_by('-total_xp')[:10]
        return User.objects.order_by('-total_xp')[:10]

class UserBadgesView(generics.ListAPIView):
    serializer_class = UserBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserBadge.objects.filter(user=self.request.user).order_by('-earned_at')

class AllBadgesView(generics.ListAPIView):
    """
    Trả về tất cả huy hiệu hiện có trong hệ thống.
    """
    queryset = Badge.objects.all().order_by('category', 'requirement_value')
    serializer_class = BadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

class RecentBadgesView(generics.ListAPIView):
    """
    Trả về các huy hiệu mới đạt được trong 1 phút qua.
    Dùng cho thông báo toast ở frontend.
    """
    serializer_class = UserBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        one_minute_ago = date.today() # Placeholder, we need timezone-aware datetime
        from django.utils import timezone
        now = timezone.now()
        one_minute_ago = now - timedelta(minutes=1)
        return UserBadge.objects.filter(user=self.request.user, earned_at__gte=one_minute_ago)

# ─────────────────────────────────────────────────
# STORE & PURCHASE (Gamification 2.0)
# ─────────────────────────────────────────────────

class StoreItemListView(generics.ListAPIView):
    queryset = StoreItem.objects.filter(is_active=True)
    serializer_class = StoreItemSerializer
    permission_classes = [permissions.IsAuthenticated]

class UserInventoryListView(generics.ListAPIView):
    serializer_class = UserInventorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserInventory.objects.filter(user=self.request.user, quantity__gt=0)

class PurchaseItemView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        item_id = request.data.get('item_id')
        
        try:
            item = StoreItem.objects.get(id=item_id, is_active=True)
        except StoreItem.DoesNotExist:
            return Response({"error": "Vật phẩm không tồn tại."}, status=status.HTTP_404_NOT_FOUND)
            
        if user.gems < item.price_gems:
            return Response({"error": "Bạn không đủ Gem để mua vật phẩm này."}, status=status.HTTP_400_BAD_REQUEST)
            
        # Quay vòng thanh toán
        user.gems -= item.price_gems
        user.save()
        
        # Thêm vào kho đồ
        inventory_item, created = UserInventory.objects.get_or_create(
            user=user,
            item=item,
            defaults={'quantity': 1}
        )
        if not created:
            inventory_item.quantity += 1
            inventory_item.save()
            
        return Response({
            "status": "success",
            "message": f"Đã mua thành công {item.name}!",
            "remaining_gems": user.gems,
            "item_name": item.name
        })
