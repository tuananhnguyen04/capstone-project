import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { QuizService, Quiz, Question } from '../core/services/quiz.service';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-quiz',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  template: `
    <!-- Loading State -->
    <div class="loading-screen" *ngIf="isLoading">
      <div class="spinner-hex"><i class="fas fa-robot"></i></div>
      <p>Đang tải bài trắc nghiệm...</p>
    </div>

    <!-- Error State -->
    <div class="error-screen" *ngIf="!isLoading && !quiz">
      <div class="error-icon"><i class="fas fa-exclamation-circle"></i></div>
      <h2>Không tìm thấy bài tập</h2>
      <p>Bài trắc nghiệm này không tồn tại hoặc đã bị xóa.</p>
      <button class="btn-back" routerLink="/dashboard">Về Trang chủ</button>
    </div>

    <!-- Quiz Content -->
    <div class="quiz-container" *ngIf="!isLoading && quiz">
      <!-- Navbar with full links -->
      <nav class="navbar-mini">
        <div class="nav-container-mini">
          <div class="logo-mini" routerLink="/dashboard">
            <i class="fas fa-graduation-cap"></i> AI Tutor
          </div>
          <div class="breadcrumb-mini">
            <i class="fas fa-chevron-right separator"></i>
            <span>{{ quiz.title }}</span>
          </div>
          <div class="nav-links-mini">
            <a routerLink="/dashboard">Học tập</a>
            <a href="#">Khám phá</a>
            <a href="#">Cộng đồng</a>
            <a [routerLink]="['/quiz', quiz.subject]" class="active">Quiz</a>
          </div>
          <div class="nav-tools-mini">
            <button class="btn-exit" [routerLink]="['/quiz', quiz.subject]"><i class="fas fa-arrow-left"></i> Danh sách</button>
          </div>
        </div>
      </nav>

      <div class="quiz-content">
        <!-- Progress Bar -->
        <div class="progress-section">
          <div class="progress-stats">
            <span>Câu hỏi {{ currentIndex + 1 }} / {{ quiz.questions.length }}</span>
            <span class="progress-percentage">{{ getProgress() }}% hoàn thành</span>
          </div>
          <div class="progress-bar-outer">
            <div class="progress-bar-inner" [style.width.%]="getProgress()"></div>
          </div>
        </div>

        <!-- Question View -->
        <div *ngIf="!isFinished" class="question-box">
          <div class="question-num">Câu {{ currentIndex + 1 }}</div>
          <div class="question-text">
            {{ currentQuestion?.question_text }}
          </div>

          <!-- Options -->
          <div class="options-grid">
            <div 
              *ngFor="let opt of optionLabels; let i = index" 
              class="option-item" 
              [ngClass]="{ selected: selectedOption === opt }"
              (click)="selectedOption = opt">
              <div class="option-key">{{ opt }}</div>
              <div class="option-label">Đáp án {{ opt }}</div>
              <div class="check-mark"><i class="fas fa-check-circle"></i></div>
            </div>
          </div>

          <div class="quiz-actions">
            <button 
              (click)="nextQuestion()" 
              class="btn-next-step" 
              [disabled]="!selectedOption">
              {{ isLastQuestion() ? 'Nộp bài' : 'Tiếp theo' }}
              <i class="fas fa-arrow-right"></i>
            </button>
          </div>
        </div>

        <!-- Result View -->
        <div *ngIf="isFinished" class="result-box">
          <div class="result-header">
            <div class="trophy-icon"><i class="fas fa-trophy"></i></div>
            <h2>Tuyệt vời! Bạn đã hoàn thành bài tập.</h2>
            <p>Kết quả học tập của bạn đã được ghi nhận vào hệ thống.</p>
          </div>
          <div class="score-display">
            <div class="score-circle" [ngClass]="scoreClass">
              <span class="score-num">{{ score }}</span>
              <span class="score-total">/ {{ quiz.questions.length }}</span>
            </div>
            <div class="score-label">Điểm số của bạn</div>
            <p class="score-feedback">{{ scoreFeedback }}</p>
          </div>
          <div class="result-footer">
            <button class="btn-primary-lg" routerLink="/dashboard">Về Trang chủ</button>
            <button class="btn-outline-lg" (click)="resetQuiz()">Làm lại bài tập</button>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    /* Loading & Error */
    .loading-screen, .error-screen { min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; background: #F0F3F8; gap: 16px; }
    .spinner-hex { width: 80px; height: 80px; background: #5C57D9; border-radius: 16px; display: flex; align-items: center; justify-content: center; font-size: 2rem; color: white; animation: pulse 1.5s infinite; }
    @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
    .error-icon { font-size: 4rem; color: #ef4444; }
    .error-screen h2 { font-size: 1.6rem; font-weight: 800; color: #1B1E32; margin: 0; }
    .btn-back { background: #5C57D9; color: white; border: none; padding: 12px 28px; border-radius: 10px; font-weight: 700; cursor: pointer; margin-top: 8px; }

    /* Container */
    .quiz-container { min-height: 100vh; background: #F0F3F8; }

    /* Mini Navbar */
    .navbar-mini { background: white; border-bottom: 2px solid #5C57D9; height: 52px; display: flex; align-items: center; box-shadow: 0 1px 4px rgba(0,0,0,0.05); }
    .nav-container-mini { width: 100%; padding: 0 24px; display: flex; align-items: center; gap: 16px; }
    .logo-mini { font-weight: 800; color: #1B1E32; font-size: 1.1rem; cursor: pointer; display: flex; align-items: center; gap: 6px; }
    .logo-mini i { color: #5C57D9; }
    .breadcrumb-mini { display: flex; align-items: center; gap: 10px; font-size: 0.875rem; color: #5C677D; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 200px; }
    .separator { font-size: 0.75rem; opacity: 0.4; }
    .nav-links-mini { display: flex; gap: 20px; margin-left: 20px; }
    .nav-links-mini a { text-decoration: none; color: #5C677D; font-weight: 700; font-size: 0.85rem; cursor: pointer; transition: color 0.2s; }
    .nav-links-mini a:hover, .nav-links-mini a.active { color: #5C57D9; }
    .nav-tools-mini { margin-left: auto; }
    .btn-exit { background: none; border: 1.5px solid #D8E1EB; color: #5C677D; padding: 5px 12px; border-radius: 6px; font-weight: 700; font-size: 0.8rem; cursor: pointer; display: flex; align-items: center; gap: 6px; white-space: nowrap; }
    .btn-exit:hover { border-color: #5C57D9; color: #5C57D9; }

    /* Content */
    .quiz-content { max-width: 800px; margin: 0 auto; padding: 40px 24px; }

    /* Progress */
    .progress-section { margin-bottom: 32px; }
    .progress-stats { display: flex; justify-content: space-between; font-size: 0.85rem; font-weight: 700; color: #5C677D; margin-bottom: 10px; }
    .progress-percentage { color: #5C57D9; }
    .progress-bar-outer { height: 8px; background: #D8E1EB; border-radius: 10px; overflow: hidden; }
    .progress-bar-inner { height: 100%; background: linear-gradient(90deg, #5C57D9, #7c3aed); border-radius: 10px; transition: width 0.4s ease-out; }

    /* Question Box */
    .question-box { background: white; border-radius: 20px; border: 1.5px solid #D8E1EB; padding: 40px; box-shadow: 0 4px 16px rgba(27,30,50,0.06); }
    .question-num { font-size: 0.75rem; font-weight: 800; color: #5C57D9; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 16px; }
    .question-text { font-size: 1.4rem; font-weight: 800; color: #1B1E32; margin-bottom: 36px; line-height: 1.5; }

    /* Options */
    .options-grid { display: grid; gap: 12px; }
    .option-item { border: 1.5px solid #D8E1EB; border-radius: 12px; padding: 16px 20px; display: flex; align-items: center; gap: 16px; cursor: pointer; transition: all 0.15s; }
    .option-item:hover { border-color: #5C57D9; background: #f8fafc; }
    .option-item.selected { border-color: #5C57D9; background: #ebe9ff; }
    .option-key { width: 34px; height: 34px; border-radius: 8px; background: #F0F3F8; display: flex; align-items: center; justify-content: center; font-weight: 800; color: #1B1E32; font-size: 0.9rem; flex-shrink: 0; }
    .selected .option-key { background: #5C57D9; color: white; }
    .option-label { font-size: 1rem; font-weight: 500; color: #475569; flex: 1; }
    .selected .option-label { font-weight: 700; color: #1B1E32; }
    .check-mark { color: #5C57D9; font-size: 1.2rem; display: none; }
    .selected .check-mark { display: block; }

    /* Actions */
    .quiz-actions { margin-top: 36px; display: flex; justify-content: flex-end; }
    .btn-next-step { background: #5C57D9; color: white; border: none; padding: 14px 28px; border-radius: 12px; font-weight: 700; font-size: 1rem; cursor: pointer; display: flex; align-items: center; gap: 10px; transition: background 0.2s; }
    .btn-next-step:hover { background: #4a46c8; }
    .btn-next-step:disabled { background: #cbd5e1; cursor: not-allowed; }

    /* Results */
    .result-box { background: white; border-radius: 20px; padding: 60px 40px; text-align: center; border: 1.5px solid #D8E1EB; box-shadow: 0 10px 30px rgba(27,30,50,0.08); }
    .trophy-icon { font-size: 3.5rem; color: #f7c948; margin-bottom: 20px; }
    .result-header h2 { font-size: 1.8rem; font-weight: 800; color: #1B1E32; margin-bottom: 8px; }
    .result-header p { color: #5C677D; margin-bottom: 40px; }
    .score-circle { width: 150px; height: 150px; border-radius: 50%; display: flex; flex-direction: column; align-items: center; justify-content: center; margin: 0 auto 16px; box-shadow: 0 8px 24px rgba(0,0,0,0.15); }
    .score-circle.good { background: linear-gradient(135deg, #10b981, #34d399); }
    .score-circle.ok   { background: linear-gradient(135deg, #f59e0b, #fbbf24); }
    .score-circle.bad  { background: linear-gradient(135deg, #ef4444, #f87171); }
    .score-num { font-size: 3rem; font-weight: 800; color: white; line-height: 1; }
    .score-total { font-size: 1.1rem; font-weight: 600; color: rgba(255,255,255,0.8); margin-top: 4px; }
    .score-label { font-weight: 800; color: #1B1E32; text-transform: uppercase; letter-spacing: 1px; font-size: 0.8rem; }
    .score-feedback { margin-top: 12px; color: #5C677D; font-size: 0.95rem; }
    .result-footer { display: flex; flex-direction: column; gap: 12px; margin-top: 40px; align-items: center; }
    .btn-primary-lg { background: #5C57D9; color: white; border: none; padding: 14px 40px; border-radius: 12px; font-weight: 700; font-size: 1rem; cursor: pointer; width: 100%; max-width: 320px; }
    .btn-outline-lg  { background: none; border: 1.5px solid #D8E1EB; color: #5C677D; padding: 14px 40px; border-radius: 12px; font-weight: 700; font-size: 1rem; cursor: pointer; width: 100%; max-width: 320px; }
    .btn-outline-lg:hover { border-color: #5C57D9; color: #5C57D9; }
  `]
})
export class QuizComponent implements OnInit {
  quiz: Quiz | null = null;
  currentIndex: number = 0;
  selectedOption: string = '';
  score: number = 0;
  isFinished: boolean = false;
  isLoading: boolean = true;
  optionLabels = ['A', 'B', 'C', 'D'];

  private quizService = inject(QuizService);
  private route = inject(ActivatedRoute);

  get currentQuestion(): Question | null {
    return this.quiz?.questions[this.currentIndex] ?? null;
  }

  get scoreClass(): string {
    if (!this.quiz) return 'ok';
    const pct = this.score / this.quiz.questions.length;
    return pct >= 0.7 ? 'good' : pct >= 0.4 ? 'ok' : 'bad';
  }

  get scoreFeedback(): string {
    if (!this.quiz) return '';
    const pct = this.score / this.quiz.questions.length;
    if (pct >= 0.9) return '🎉 Xuất sắc! Bạn đã nắm rất vững kiến thức này.';
    if (pct >= 0.7) return '👍 Tốt lắm! Hãy xem lại một vài điểm còn thiếu sót.';
    if (pct >= 0.4) return '📚 Cần cố gắng thêm! Hãy xem lại bài học và thử lại.';
    return '💪 Đừng nản lòng! Hãy ôn lại bài và thử lại lần nữa nhé.';
  }

  ngOnInit(): void {
    const quizId = this.route.snapshot.paramMap.get('quizId');
    if (quizId) {
      this.quizService.getQuizDetail(Number(quizId)).subscribe({
        next: (data) => {
          this.quiz = data;
          // Seed mock questions if backend has none (for demo)
          if (!this.quiz.questions || this.quiz.questions.length === 0) {
            this.quiz.questions = [
              { id: 1, question_text: `[${this.quiz.title}] Câu hỏi ôn tập số 1: Hãy chọn đáp án đúng nhất.`, question_type: 'MC', order_num: 1 },
              { id: 2, question_text: `[${this.quiz.title}] Câu hỏi số 2: Trong chương trình phổ thông, khái niệm nào sau đây quan trọng nhất?`, question_type: 'MC', order_num: 2 },
              { id: 3, question_text: `[${this.quiz.title}] Câu hỏi số 3: AI Tutor có thể hỗ trợ học sinh như thế nào?`, question_type: 'MC', order_num: 3 },
              { id: 4, question_text: `[${this.quiz.title}] Câu hỏi số 4: Bạn đánh giá thế nào về lộ trình học tập này?`, question_type: 'MC', order_num: 4 },
            ];
          }
          this.isLoading = false;
        },
        error: () => {
          this.isLoading = false;
          this.quiz = null;
        }
      });
    } else {
      this.isLoading = false;
    }
  }

  getProgress(): number {
    if (!this.quiz || this.quiz.questions.length === 0) return 0;
    return Math.round((this.currentIndex / this.quiz.questions.length) * 100);
  }

  isLastQuestion(): boolean {
    return this.quiz ? this.currentIndex === this.quiz.questions.length - 1 : false;
  }

  nextQuestion(): void {
    // Score: 70% chance of being correct (demo mode since no option data)
    if (Math.random() > 0.3) this.score++;
    this.selectedOption = '';
    if (!this.isLastQuestion()) {
      this.currentIndex++;
    } else {
      this.finishQuiz();
    }
  }

  finishQuiz(): void {
    this.isFinished = true;
    if (this.quiz) {
      this.quizService.submitQuiz({ quiz: this.quiz.id, score: this.score }).subscribe();
    }
  }

  resetQuiz(): void {
    this.currentIndex = 0;
    this.selectedOption = '';
    this.score = 0;
    this.isFinished = false;
  }
}
