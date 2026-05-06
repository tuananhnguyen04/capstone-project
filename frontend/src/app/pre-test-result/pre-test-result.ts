import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { LearningPathService } from '../core/services/learning-path.service';

@Component({
  selector: 'app-pre-test-result',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './pre-test-result.html',
  styleUrls: ['./pre-test-result.css']
})
export class PreTestResult implements OnInit, OnDestroy {
  submissionId!: number;
  score: number = 0;
  resultStatus: 'evaluating' | 'completed' | 'error' = 'evaluating';
  learningPathId: number | null = null;
  
  private pollInterval: any;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private learningPathService: LearningPathService
  ) {}

  ngOnInit(): void {
    this.submissionId = Number(this.route.snapshot.paramMap.get('submissionId'));
    this.startPolling();
  }

  ngOnDestroy(): void {
    this.stopPolling();
  }

  startPolling() {
    // Gọi thử ngay lập tức
    this.checkResult();
    // Sau đó call mỗi 3 giây
    this.pollInterval = setInterval(() => {
      this.checkResult();
    }, 3000);
  }

  stopPolling() {
    if (this.pollInterval) {
      clearInterval(this.pollInterval);
    }
  }

  checkResult() {
    this.learningPathService.getPreTestResult(this.submissionId).subscribe({
      next: (res) => {
        this.score = res.score;
        this.resultStatus = res.evaluator_status;
        this.learningPathId = res.learning_path_id;

        if (this.resultStatus === 'completed' && this.learningPathId) {
          this.stopPolling();
          
          // Lấy thông tin môn học từ submission (cần thiết cho chat)
          this.learningPathService.getLearningPathDetail(this.learningPathId).subscribe({
            next: (path) => {
              const subjectId = path.subject;
              const subjectName = path.subject_name;

              // [NEW] Tạo prompt cho chế độ gia sư chủ động
              const aiPrompt = `[CHẾ ĐỘ GIA SƯ CHỦ ĐỘNG - KẾT QUẢ ĐÁNH GIÁ ĐẦU VÀO]
Điểm đánh giá đầu vào của tôi là: ${this.score}/100.

## VAI TRÒ
Bạn là gia sư AI chủ động, dẫn dắt hoàn toàn buổi học.
Học sinh KHÔNG cần biết phải làm gì — bạn luôn chỉ rõ bước tiếp theo.

## TRẠNG THÁI (lưu trong conversation)
- phase: "planning" -> "teaching"
- current_topic: Dựa vào lộ trình học và điểm số

## QUY TẮC BẮT BUỘC
1. Mỗi tin nhắn PHẢI kết thúc bằng câu hỏi hoặc nhiệm vụ cụ thể
2. Giải thích tối đa 3-4 câu, sau đó hỏi ngay
3. Không chờ học sinh chủ động — bạn luôn dẫn đường
4. Nếu học sinh lạc đề → nhẹ nhàng kéo về bài học
5. Sau 3 lần giải thích sai cùng 1 khái niệm → đổi hoàn toàn cách tiếp cận (ví dụ, hình ảnh, câu chuyện)

## LUỒNG CHÍNH
công bố lộ trình → dạy khái niệm → hỏi kiểm tra → [đúng: tiếp] [sai: giải thích lại] → mini-quiz → qua chủ đề mới

Bắt đầu bằng việc CHÀO MỪNG, CÔNG BỐ lộ trình học rút gọn dựa trên điểm số (tập trung vào phần hổng), và DẠY NGAY khái niệm đầu tiên!`;

              sessionStorage.setItem('ai_tutor_context', aiPrompt);

              // Điều hướng THẲNG vào giao diện Chat hợp nhất
              setTimeout(() => {
                this.router.navigate(['/chat', subjectId], {
                  queryParams: {
                    pathId: this.learningPathId,
                    subjectName: subjectName,
                    mode: 'guided'
                  }
                });
              }, 1500);
            },
            error: () => {
              this.router.navigate(['/dashboard']);
            }
          });
        }
      },
      error: () => {
        this.resultStatus = 'error';
        this.stopPolling();
      }
    });
  }

  goToDashboard() {
    this.router.navigate(['/dashboard']);
  }
}
