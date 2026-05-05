import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { LearningPathService, PreTestQuestion } from '../core/services/learning-path.service';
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
  subjectId!: number;
  chapterId!: number;
  chapterTitle = '';
  quizId!: number;
  questions: PreTestQuestion[] = [];

  isLoading = true;
  isSubmitting = false;
  showResultModal = false;
  testCompleted = false;

  answers: { [questionId: string]: number } = {};
  score: number = 0;
  correctCount: number = 0;
  totalCount: number = 0;

  private platformId = inject(PLATFORM_ID);

  get answeredCount(): number { return Object.keys(this.answers).length; }
  get progressPercent(): number {
    return this.questions.length > 0 ? (this.answeredCount / this.questions.length) * 100 : 0;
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
    const token = localStorage.getItem('access_token');
    const headers = new HttpHeaders({ Authorization: `Bearer ${token}` });
    const url = `${getBackendUrl(this.platformId)}/api/quiz/chapter-test/?chapter_id=${this.chapterId}`;

    this.http.get<any>(url, { headers }).subscribe({
      next: (res) => {
        console.log('Chapter test data received:', res);
        this.chapterTitle = res.chapter_title || `Kiểm tra Chương`;
        this.questions = res.questions || [];
        this.quizId = res.chapter_id;
        this.isLoading = false;
      },
      error: (err) => {
        console.error('Lỗi tải bài test theo chương:', err);
        this.isLoading = false;
        // Hiển thị thêm thông tin lỗi nếu có
        const errMsg = err.error?.error || err.message || 'Lỗi không xác định';
        alert(`Không tải được bài test: ${errMsg}`);
      }
    });
  }

  selectOption(questionId: number, answerId: number) {
    this.answers[String(questionId)] = answerId;
  }

  isSelected(questionId: number, answerId: number): boolean {
    return this.answers[String(questionId)] === answerId;
  }

  canSubmit(): boolean {
    return Object.keys(this.answers).length === this.questions.length;
  }

  submitTest() {
    if (!this.canSubmit()) return;
    this.isSubmitting = true;

    const token = localStorage.getItem('access_token');
    const headers = new HttpHeaders({ Authorization: `Bearer ${token}` });
    const url = `${getBackendUrl(this.platformId)}/api/quiz/chapter-test/submit/`;
    
    const body = {
      chapter_id: this.chapterId,
      answers: this.answers
    };

    this.http.post<any>(url, body, { headers }).subscribe({
      next: (res) => {
        console.log('Test result received:', res);
        this.questions = res.questions; // Cập nhật danh sách câu hỏi CÓ đáp án đúng & giải thích
        this.score = res.score;
        this.correctCount = res.correct_count;
        this.totalCount = res.total_questions;
        this.isSubmitting = false;
        this.showResultModal = true;
        this.testCompleted = true;
      },
      error: (err) => {
        console.error('Lỗi nộp bài test:', err);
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
