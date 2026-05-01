"""
Battle Views: Accept challenge and submit answers.
"""
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.gamification.models import DailyQuest
from ..models import Battle, BattleResult
from ..serializers import BattleDetailSerializer, SubmitAnswersSerializer
from ..services import redis_client, scoring


class BattleDetailView(APIView):
    """
    GET  /api/battle/<id>/  — Get battle info + questions to render UI.
    POST /api/battle/<id>/accept/ — Opponent accepts → status = in_progress.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, battle_id):
        battle = get_object_or_404(Battle, pk=battle_id)

        # Only participants can view
        if request.user not in [battle.challenger, battle.opponent]:
            return Response({'error': 'Bạn không phải thành viên của trận đấu này.'}, status=403)

        # Attach question data for the frontend
        serialized = BattleDetailSerializer(battle).data
        quests = DailyQuest.objects.filter(pk__in=battle.question_ids).values(
            'id', 'question_text', 'options', 'grade_level', 'correct_answer'
        )
        # Return in the same order as question_ids (important for consistency)
        quest_map = {q['id']: q for q in quests}
        serialized['questions'] = [quest_map[qid] for qid in battle.question_ids if qid in quest_map]

        return Response(serialized)


class BattleAcceptView(APIView):
    """POST /api/battle/<int:battle_id>/accept/ — Opponent accepts the challenge."""
    permission_classes = [IsAuthenticated]

    def post(self, request, battle_id):
        from django.db import transaction
        with transaction.atomic():
            battle = Battle.objects.select_for_update().get(pk=battle_id, opponent=request.user)
            
            if battle.status != Battle.STATUS_PENDING:
                return Response({'error': 'Trận đấu không còn ở trạng thái chờ.'}, status=400)
            
            battle.status = Battle.STATUS_IN_PROGRESS
            # Set fresh expiry for active battle (30 mins)
            from django.utils import timezone
            from datetime import timedelta
            battle.expires_at = timezone.now() + timedelta(minutes=30)
            battle.save(update_fields=['status', 'expires_at'])

            # Update Redis for fast synchronization
            redis_client.set_battle_state(battle.id, {
                'status':        battle.status,
                'challenger_id': battle.challenger_id,
                'opponent_id':   battle.opponent_id,
            })

            return Response({'status': 'accepted', 'battle_id': battle.id})


class BattleDeclineView(APIView):
    """POST /api/battle/<int:battle_id>/decline/ — Opponent declines the challenge."""
    permission_classes = [IsAuthenticated]

    def post(self, request, battle_id):
        battle = get_object_or_404(Battle, pk=battle_id, opponent=request.user)
        
        if battle.status != Battle.STATUS_PENDING:
            return Response({'error': 'Không thể từ chối trận đấu này.'}, status=400)
        
        battle.status = Battle.STATUS_CANCELLED
        battle.save(update_fields=['status'])

        # Notify participants via Redis
        redis_client.set_battle_state(battle.id, {'status': battle.status})

        return Response({'status': 'declined'})


class BattleSubmitView(APIView):
    """POST /api/battle/<id>/submit/ — Player submits their answers."""
    permission_classes = [IsAuthenticated]

    def post(self, request, battle_id):
        battle = get_object_or_404(Battle, pk=battle_id)
        user   = request.user

        # Only participants can submit
        if user not in [battle.challenger, battle.opponent]:
            return Response({'error': 'Bạn không phải thành viên của trận đấu này.'}, status=403)

        if battle.status not in [Battle.STATUS_PENDING, Battle.STATUS_IN_PROGRESS]:
            return Response({'error': 'Trận đấu này đã kết thúc.'}, status=400)

        # Prevent double submission
        if BattleResult.objects.filter(battle=battle, player=user).exists():
            return Response({'error': 'Bạn đã nộp bài cho trận đấu này rồi.'}, status=400)

        # Validate payload
        ser = SubmitAnswersSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        answer_log = ser.validated_data['answer_log']

        # Get correct answers from DB
        quests = DailyQuest.objects.filter(pk__in=battle.question_ids)
        correct_answers = {str(q.id): q.correct_answer for q in quests}

        # Calculate score
        result_data = scoring.calculate_score(answer_log, correct_answers)

        # Save result
        BattleResult.objects.create(
            battle=battle,
            player=user,
            score=result_data['score'],
            correct_count=result_data['correct_count'],
            total_time=result_data['total_time'],
            answer_log=answer_log,
        )

        # Mark as submitted in Redis
        redis_client.mark_player_submitted(battle.id, user.id)

        # Check if BOTH players have submitted → finalize
        if redis_client.both_players_submitted(battle.id, battle.challenger_id, battle.opponent_id):
            return self._finalize_battle(battle)

        return Response({
            'status': 'submitted',
            'message': 'Đã nộp bài! Đang chờ đối thủ hoàn thành...',
            'your_score': result_data['score'],
        })

    def _finalize_battle(self, battle: Battle) -> Response:
        """Compare results, set winner, award rewards/penalties, and return final outcome."""
        from django.db import transaction
        from django.db.models import F

        with transaction.atomic():
            # Lock the battle record to prevent race conditions
            battle = Battle.objects.select_for_update().get(pk=battle.id)
            
            if battle.status == Battle.STATUS_COMPLETED:
                return Response({'status': 'completed', 'message': 'Trận đấu đã được xử lý.'})

            results = list(battle.results.select_related('player').all())
            if len(results) < 2:
                return Response({'status': 'submitted', 'message': 'Đang xử lý kết quả...'})

            result_map = {r.player_id: r for r in results}
            r_challenger = result_map.get(battle.challenger_id)
            r_opponent   = result_map.get(battle.opponent_id)

            winner_result = scoring.determine_winner(r_challenger, r_opponent)
            
            battle.status = Battle.STATUS_COMPLETED
            battle.winner = winner_result.player if winner_result else None
            battle.save(update_fields=['status', 'winner'])

            # ─────────────────────────────────────────────────
            # REWARDS & PENALTIES
            # ─────────────────────────────────────────────────
            winner = battle.winner
            
            if winner:
                loser = battle.opponent if winner == battle.challenger else battle.challenger
                w_result = result_map.get(winner.id)
                
                # Winner: +Score as XP, +10 Gems
                winner.total_xp += w_result.score
                winner.gems += 10
                winner.update_rank(commit=False)
                winner.save(update_fields=['total_xp', 'gems', 'rank'])
                
                # Loser: -50 XP (clamped at 0)
                loser.total_xp = max(0, loser.total_xp - 50)
                loser.update_rank(commit=False)
                loser.save(update_fields=['total_xp', 'rank'])
            else:
                # Draw: Each gets 50% score as XP
                for res in results:
                    p = res.player
                    p.total_xp += int(res.score * 0.5)
                    p.update_rank(commit=False)
                    p.save(update_fields=['total_xp', 'rank'])

            # Cleanup Redis
            redis_client.cleanup_battle(battle.id, battle.challenger_id, battle.opponent_id)

        return Response({
            'status':    'completed',
            'winner':    battle.winner.username if battle.winner else None,
            'is_draw':   battle.winner is None,
            'your_score':    result_map.get(self.request.user.id).score if result_map.get(self.request.user.id) else 0,
            'opponent_score': next(r.score for r in results if r.player_id != self.request.user.id),
        })
