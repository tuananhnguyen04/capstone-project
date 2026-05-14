import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { LearningPathService } from '../core/services/learning-path.service';
import { Chart, registerables } from 'chart.js';

Chart.register(...registerables);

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
  subjectId: number | null = null;
  subjectName: string = '';
  chapterTitle: string = '';
  aiFeedback: string = '';
  wrongChapters: string[] = [];
  nextChapterId: number | null = null;
  chapterId: number | null = null;
  questions: any[] = [];
  userAnswers: {[key: string]: number} = {};
  bloomAnalysis: any = null;
  private chart: any;
  get isMastered(): boolean {
    return this.score >= 80;
  }

  get correctCount(): number {
    return this.questions.filter(q => this.userAnswers[q.id] === this.getCorrectAnswerId(q)).length;
  }

  get wrongCount(): number {
    return Math.max((this.questions?.length || 0) - this.correctCount, 0);
  }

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
    this.checkResult();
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
    // Gọi chapter-test result API (luồng chính)
    this.learningPathService.getChapterTestResult(this.submissionId).subscribe({
      next: (res) => {
        this.score = res.score;
        this.resultStatus = res.evaluator_status;
        this.learningPathId = res.learning_path_id;
        this.aiFeedback = res.ai_feedback || '';
        this.subjectId = res.subject_id || null;
        this.chapterId = res.chapter_id || null;
        this.nextChapterId = res.next_chapter_id || null;
        this.subjectName = res.subject_name || '';
        this.chapterTitle = res.chapter_title || '';
        this.wrongChapters = res.wrong_chapters || [];
        this.questions = res.questions || [];
        this.userAnswers = res.user_answers || {};

        if (this.resultStatus === 'completed' && this.learningPathId) {
          this.bloomAnalysis = res.bloom_analysis;
          this.stopPolling();
          // Đợi DOM render xong rồi vẽ biểu đồ
          setTimeout(() => this.createChart(), 100);
        }
      },
      error: () => {
        this.resultStatus = 'error';
        this.stopPolling();
      }
    });
  }

  // Hướng B: đi thẳng vào Roadmap Timeline (/learning-path/:id)
  startLearning() {
    if (this.isMastered && this.nextChapterId) {
      // Nếu đã master -> Chuyển sang test chương tiếp theo
      this.router.navigate(['/chapter-test', this.subjectId, this.nextChapterId]);
    } else if (this.learningPathId) {
      this.router.navigate(['/learning-path', this.learningPathId]);
    } else {
      this.router.navigate(['/dashboard']);
    }
  }

  goToDashboard() {
    this.router.navigate(['/dashboard']);
  }

  getCorrectAnswerId(question: any): number | null {
    if (!question || !question.answers) return null;
    const correct = question.answers.find((a: any) => a.is_correct);
    return correct ? correct.id : null;
  }

  createChart() {
    const canvas = document.getElementById('bloomRadarChart') as HTMLCanvasElement;
    if (!canvas || !this.bloomAnalysis) return;

    if (this.chart) {
      this.chart.destroy();
    }

    const labels = [
      'Nhận biết',
      'Thông hiểu',
      'Vận dụng',
      'Phân tích',
      'Đánh giá',
      'Sáng tạo'
    ];

    const dataValues = [
      this.bloomAnalysis.bloom_1 || 0,
      this.bloomAnalysis.bloom_2 || 0,
      this.bloomAnalysis.bloom_3 || 0,
      this.bloomAnalysis.bloom_4 || 0,
      this.bloomAnalysis.bloom_5 || 0,
      this.bloomAnalysis.bloom_6 || 0
    ];

    this.chart = new Chart(canvas, {
      type: 'radar',
      data: {
        labels: labels,
        datasets: [{
          label: 'Mức độ thông thạo (%)',
          data: dataValues,
          fill: true,
          backgroundColor: 'rgba(54, 162, 235, 0.2)',
          borderColor: 'rgb(54, 162, 235)',
          pointBackgroundColor: 'rgb(54, 162, 235)',
          pointBorderColor: '#fff',
          pointHoverBackgroundColor: '#fff',
          pointHoverBorderColor: 'rgb(54, 162, 235)'
        }]
      },
      options: {
        elements: {
          line: {
            borderWidth: 3
          }
        },
        scales: {
          r: {
            angleLines: {
              color: 'rgba(255, 255, 255, 0.2)'
            },
            grid: {
              color: 'rgba(255, 255, 255, 0.2)'
            },
            pointLabels: {
              color: '#fff',
              font: {
                size: 12
              }
            },
            ticks: {
              display: false,
              stepSize: 20
            },
            suggestedMin: 0,
            suggestedMax: 100
          }
        },
        plugins: {
          legend: {
            display: false
          }
        }
      }
    });
  }
}
