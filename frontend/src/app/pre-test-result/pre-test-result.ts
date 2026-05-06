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
  subjectId: number | null = null;
  subjectName: string = '';
  chapterTitle: string = '';
  aiFeedback: string = '';
  wrongChapters: string[] = [];
  questions: any[] = [];
  userAnswers: {[key: string]: number} = {};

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
        this.subjectName = res.subject_name || '';
        this.chapterTitle = res.chapter_title || '';
        this.wrongChapters = res.wrong_chapters || [];
        this.questions = res.questions || [];
        this.userAnswers = res.user_answers || {};

        if (this.resultStatus === 'completed' && this.learningPathId) {
          this.stopPolling();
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
    if (this.learningPathId) {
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
}
