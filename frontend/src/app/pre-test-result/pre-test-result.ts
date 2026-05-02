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
