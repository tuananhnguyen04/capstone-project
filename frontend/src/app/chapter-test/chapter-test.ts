import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { HttpClient } from '@angular/common/http';
import { getBackendUrl } from '../core/utils/api-base.util';
import { PLATFORM_ID, inject } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';
import katex from 'katex';

@Component({
  selector: 'app-chapter-test',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './chapter-test.html',
  styleUrls: ['./chapter-test.css']
})
export class ChapterTest implements OnInit, OnDestroy {
  // Route params
  subjectId!: number;
  chapterId!: number;

  // UI state
  chapterTitle = '';
  isLoading = true;
  isSubmitting = false;
  showResultModal = false;
  testCompleted = false;

  // Data
  quizId!: number;
  questions: any[] = [];
  answers: { [questionId: string]: number } = {};

  // Results
  score: number = 0;
  correctCount: number = 0;
  totalCount: number = 0;

  private platformId = inject(PLATFORM_ID);

  // Getters for Template
  get answeredCount(): number {
    return Object.keys(this.answers).length;
  }

  get progressPercent(): number {
    if (!this.questions || this.questions.length === 0) return 0;
    return (this.answeredCount / this.questions.length) * 100;
  }

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private http: HttpClient,
    private sanitizer: DomSanitizer
  ) {}

  ngOnInit(): void {
    this.subjectId = Number(this.route.snapshot.paramMap.get('subjectId'));
    this.chapterId = Number(this.route.snapshot.paramMap.get('chapterId'));
    
    if (isPlatformBrowser(this.platformId)) {
      this.loadChapterTest();
    }
  }

  ngOnDestroy(): void {}

  loadChapterTest() {
    this.isLoading = true;
    const url = `${getBackendUrl(this.platformId)}/api/quiz/chapter-test/?chapter_id=${this.chapterId}`;

    this.http.get<any>(url).subscribe({
      next: (res) => {
        this.chapterTitle = res.chapter_title || `Kiểm tra Chương`;
        this.questions = res.questions || [];
        this.quizId = res.chapter_id;
        this.isLoading = false;
      },
      error: (err) => {
        console.error('Lỗi tải bài test:', err);
        this.isLoading = false;
        alert(`Không tải được bài test: ${err.error?.error || 'Lỗi kết nối'}`);
      }
    });
  }

  selectOption(questionId: number, answerId: number) {
    if (this.testCompleted) return;
    this.answers[String(questionId)] = answerId;
  }

  isSelected(questionId: number, answerId: number): boolean {
    return this.answers[String(questionId)] === answerId;
  }

  canSubmit(): boolean {
    return this.questions.length > 0 && this.answeredCount === this.questions.length;
  }

  submitTest() {
    if (!this.canSubmit()) return;
    this.isSubmitting = true;

    const url = `${getBackendUrl(this.platformId)}/api/quiz/chapter-test/submit/`;
    
    const body = {
      chapter_id: this.chapterId,
      answers: this.answers
    };

    this.http.post<any>(url, body).subscribe({
      next: (res) => {
        this.questions = res.questions; 
        this.score = res.score;
        this.correctCount = res.correct_count;
        this.totalCount = res.total_questions;
        this.isSubmitting = false;
        this.showResultModal = true;
        this.testCompleted = true;
      },
      error: (err) => {
        console.error('Lỗi nộp bài:', err);
        this.isSubmitting = false;
        alert('Không thể nộp bài, vui lòng thử lại.');
      }
    });
  }

  getScoreLabel(): string {
    if (this.score >= 80) return 'Xuất sắc! 🏆';
    if (this.score >= 60) return 'Khá tốt! 👍';
    if (this.score >= 40) return 'Cần cố gắng thêm 📖';
    return 'Cần ôn lại chương này 💪';
  }

  getScoreColor(): string {
    if (this.score >= 80) return '#22c55e';
    if (this.score >= 60) return '#f59e0b';
    if (this.score >= 40) return '#f97316';
    return '#ef4444';
  }

  isCorrect(q: any): boolean {
    const correctAnswer = q.answers.find((a: any) => a.is_correct);
    return this.answers[String(q.id)] === correctAnswer?.id;
  }

  getUserChoiceText(q: any): string {
    const choiceId = this.answers[String(q.id)];
    return q.answers.find((a: any) => a.id === choiceId)?.answer_text || 'Chưa chọn';
  }

  getCorrectChoiceText(q: any): string {
    return q.answers.find((a: any) => a.is_correct)?.answer_text || '';
  }

  tryAgain() {
    this.answers = {};
    this.showResultModal = false;
    this.testCompleted = false;
    this.score = 0;
  }

  goBack() {
    this.router.navigate(['/select-chapter', this.subjectId]);
  }

  goToDashboard() {
    this.router.navigate(['/dashboard']);
  }

  goToLearningPath() {
    // Dùng interceptor tự gắn token (auth_token), không set header thủ công
    const url = `${getBackendUrl(this.platformId)}/api/users/learning-path/?subject_id=${this.subjectId}`;

    this.http.get<any[]>(url).subscribe({
      next: (paths) => {
        if (paths && paths.length > 0) {
          this.router.navigate(['/learning-path', paths[0].id]);
        } else {
          // Fallback khi học sinh chưa có lộ trình học cho môn này
          alert('Bạn chưa có Lộ trình học cho môn này. Hệ thống sẽ chuyển đến bài Đánh giá đầu vào để tạo lộ trình!');
          this.router.navigate(['/pre-test', this.subjectId]);
        }
      },
      error: () => this.router.navigate(['/dashboard'])
    });
  }

  renderMath(text: string): SafeHtml {
    if (!text) return '';
    try {
      let processed = text;
      processed = processed.replace(/\$\$([\s\S]+?)\$\$/g, (_, f) => katex.renderToString(f, { displayMode: true, throwOnError: false }));
      processed = processed.replace(/\\\[([\s\S]+?)\\\]/g, (_, f) => katex.renderToString(f, { displayMode: true, throwOnError: false }));
      processed = processed.replace(/\$([^$\n]+)\$/g, (_, f) => katex.renderToString(f, { displayMode: false, throwOnError: false }));
      processed = processed.replace(/\\\(([\s\S]+?)\\\)/g, (_, f) => katex.renderToString(f, { displayMode: false, throwOnError: false }));
      return this.sanitizer.bypassSecurityTrustHtml(processed);
    } catch (e) {
      return text;
    }
  }
}
