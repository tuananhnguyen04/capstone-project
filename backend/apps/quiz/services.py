import httpx
import threading
import os
from django.conf import settings

AI_SERVICE_URL = os.environ.get("AI_SERVICE_URL", "http://edututor_ai:8001")
AI_SERVICE_KEY = os.environ.get("AI_SERVICE_KEY", "dev-ai-key-edututor-2024")
AI_HEADERS = {"X-AI-Service-Key": AI_SERVICE_KEY}

class AIEvaluatorService:
    """
    Service chuyên trách xử lý giao tiếp với AI Service cho hệ thống Learning Path.
    Đảm bảo tách biệt hoàn toàn với logic của hệ thống PvP/DailyQuest.
    """
    
    @staticmethod
    def trigger_pretest_evaluation(user_id, subject_id, subject_name, grade_level, score, wrong_chapters, chapter_scores=None):
        """
        Gửi kết quả bài thi đầu vào cho AI để phân tích và tạo lộ trình học tập.
        Chạy không đồng bộ (fire-and-forget) để không làm treo UI.
        """
        def _call_ai_worker():
            try:
                # Timeout dài (120s) vì AI phân tích và tạo lộ trình mất nhiều thời gian
                with httpx.Client(timeout=120.0) as client:
                    client.post(
                        f"{AI_SERVICE_URL}/api/v1/evaluate-pretest",
                        json={
                            "user_id": user_id,
                            "subject_id": subject_id,
                            "subject_name": subject_name,
                            "grade_level": grade_level,
                            "score": score,
                            "wrong_chapters": wrong_chapters,
                            "chapter_scores": chapter_scores or {}
                        },
                        headers=AI_HEADERS
                    )
            except Exception as e:
                print(f"⚠️ [AIEvaluatorService] Lỗi khi gọi AI Service: {str(e)}")

        # Chạy task trong thread riêng để tránh block Django process chính
        thread = threading.Thread(target=_call_ai_worker, daemon=True)
        thread.start()
