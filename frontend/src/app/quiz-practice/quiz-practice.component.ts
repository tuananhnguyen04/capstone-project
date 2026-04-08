import {
  Component, OnInit, OnDestroy, inject, PLATFORM_ID, ChangeDetectorRef
} from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { DomSanitizer, SafeUrl } from '@angular/platform-browser';
import { Subscription } from 'rxjs';
import { SubjectService, Subject } from '../core/services/subject.service';
import { ChatService } from '../core/services/chat.service';
import { AuthService } from '../core/services/auth.service';
import { QuizService, PracticeQuestion } from '../core/services/quiz.service';

// ─ Kiểu trạng thái Quiz ─
type QuizState = 'topic_select' | 'generating' | 'quiz_active' | 'result';

// ─ Câu hỏi đã được mở rộng với trạng thái học sinh ─
interface AnsweredQuestion extends PracticeQuestion {
  selected_index: number | null;  // null = chưa trả lời
  is_correct: boolean | null;
  show_explanation: boolean;
}

@Component({
  selector: 'app-quiz-practice',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  templateUrl: './quiz-practice.component.html',
  styleUrls: ['./quiz-practice.component.css']
})
export class QuizPracticeComponent implements OnInit, OnDestroy {

  // ─ Services (Inject Pattern nhất quán với codebase hiện tại) ─
  private platformId = inject(PLATFORM_ID);
  private route = inject(ActivatedRoute);
  private subjectService = inject(SubjectService);
  private chatService = inject(ChatService);
  private authService = inject(AuthService);
  private quizService = inject(QuizService);
  private sanitizer = inject(DomSanitizer);
  private cdr = inject(ChangeDetectorRef);

  // ─ Subscription quản lý để tránh memory leak ─
  private subs = new Subscription();

  // ─ Dữ liệu ─
  subject: Subject | null = null;
  subjectId: number = 0;

  // ─ Quản lý Quiz ─
  quizState: QuizState = 'topic_select';
  customTopic: string = '';
  numQuestions: number = 5;
  questions: AnsweredQuestion[] = [];
  currentIndex: number = 0;
  readonly PASSING_SCORE = 70;

  // ─ UI helpers ─
  errorMessage: string = '';
  isDataLoading: boolean = true; // riêng biệt với quizState để không xung đột
  readonly optionLabels = ['A', 'B', 'C', 'D'];

  // ─ Computed getters ─
  get currentQuestion(): AnsweredQuestion | null {
    return this.questions[this.currentIndex] ?? null;
  }

  get scorePercent(): number {
    if (this.questions.length === 0) return 0;
    const correct = this.questions.filter(q => q.is_correct === true).length;
    return Math.round((correct / this.questions.length) * 100);
  }

  get isPassed(): boolean {
    return this.scorePercent >= this.PASSING_SCORE;
  }

  get correctCount(): number {
    return this.questions.filter(q => q.is_correct === true).length;
  }

  // ─ [FIX #1] Dùng method trả về object cho ngClass thay vì string cho [class] ─
  // Lý do: [class]="string" override toàn bộ class gốc, gây mất style btn-option.
  // [ngClass]="object" chỉ THÊM/XÓA class, giữ nguyên class gốc.
  getOptionNgClass(q: AnsweredQuestion, i: number): Record<string, boolean> {
    const notAnswered = q.selected_index === null;
    return {
      'correct': !notAnswered && i === q.correct_index,
      'wrong':   !notAnswered && i === q.selected_index && !q.is_correct,
      'dimmed':  !notAnswered && i !== q.correct_index && i !== q.selected_index,
    };
  }

  ngOnInit(): void {
    // [FIX SSR] Cho phép server nạp thông tin môn học để render sẵn UI đồng bộ với Client.
    // Vì thông tin môn học là công khai nên SSR có thể fetch trực tiếp mà không cần Token.
    this.subjectId = Number(this.route.snapshot.paramMap.get('subjectId') ?? 0);

    if (!this.subjectId) {
      this.errorMessage = 'Thiếu thông tin môn học. Hãy quay lại Dashboard.';
      this.isDataLoading = false;
      return;
    }

    const sub = this.subjectService.getSubjectDetail(this.subjectId).subscribe({
      next: (s) => {
        this.subject = s;
        this.customTopic = s.name; // Mặc định chủ đề là tên môn học
        this.isDataLoading = false;
        
        // Fix NG0100: Chỉ detectChanges trên browser nếu dữ liệu trả về từ cache (đồng bộ)
        if (isPlatformBrowser(this.platformId)) {
          this.cdr.detectChanges();
        }
      },
      error: (err) => {
        console.error('[QuizPractice] Failed to load subject:', err);
        this.errorMessage = `Không tải được thông tin môn học (ID: ${this.subjectId}). Hãy thử lại.`;
        this.isDataLoading = false;
        if (isPlatformBrowser(this.platformId)) {
          this.cdr.detectChanges();
        }
      }
    });

    this.subs.add(sub);
  }

  ngOnDestroy(): void {
    // Hủy toàn bộ subscription khi rời trang, tránh memory leak
    this.subs.unsubscribe();
  }

  /** Gọi AI stream sinh bài tập theo chủ đề */
  generateQuiz(): void {
    if (!this.customTopic.trim()) {
      this.errorMessage = 'Vui lòng nhập chủ đề muốn làm bài tập.';
      return;
    }
    this.errorMessage = '';
    this.quizState = 'generating';

    const studentId = this.authService.getUserId() ?? 0;
    const subjectName = this.subject?.name ?? '';
    const schemaTemplate = `
[
  {
    "question": "Nội dung câu hỏi?",
    "options": ["A", "B", "C", "D"],
    "correct_index": 0,
    "explanation": "Giải thích chi tiết"
  }
]`;
    const message = `Tạo ${this.numQuestions} câu hỏi trắc nghiệm chuyên sâu về "${this.customTopic}" môn ${subjectName}.
YÊU CẦU BẮT BUỘC: Chỉ trả về MỘT MẢNG JSON duy nhất, tuyệt đối không có text nào khác ngoài khối \`\`\`json ... \`\`\`. 
Schema chính xác như sau: ${schemaTemplate}
Lưu ý: correct_index là vị trí đáp án đúng trong mảng options (0 đến 3).`;

    let fullText = '';

    const sub = this.chatService.getChatStream(message, studentId, subjectName, []).subscribe({
      next: (chunk: any) => {
        if (chunk?.type === 'token') fullText += chunk.content;

        if (chunk?.type === 'done') {
          const parsed = this.quizService.parseAIQuestions(fullText);
          if (parsed.length === 0) {
            this.errorMessage = 'AI không sinh ra bài tập dạng JSON. Hãy thử lại hoặc đổi chủ đề.';
            this.quizState = 'topic_select';
            this.cdr.detectChanges();
            return;
          }
          this.questions = parsed.map(q => ({
            ...q,
            selected_index: null,
            is_correct: null,
            show_explanation: false
          }));
          this.currentIndex = 0;
          this.quizState = 'quiz_active';
          this.cdr.detectChanges();
        }
      },
      error: (err) => {
        console.error('[QuizPractice] AI stream error:', err);
        this.errorMessage = 'Kết nối AI gặp sự cố. Hãy kiểm tra lại và thử lại.';
        this.quizState = 'topic_select';
        this.cdr.detectChanges();
      }
    });

    this.subs.add(sub);
  }

  /** Học sinh chọn đáp án (không cho chọn lại sau khi đã chọn) */
  selectAnswer(optionIndex: number): void {
    const q = this.currentQuestion;
    if (!q || q.selected_index !== null) return;

    q.selected_index = optionIndex;
    q.is_correct = optionIndex === q.correct_index;
    q.show_explanation = true;
  }

  /** Sang câu tiếp theo hoặc kết thúc */
  nextQuestion(): void {
    if (this.currentIndex < this.questions.length - 1) {
      this.currentIndex++;
    } else {
      this.quizState = 'result';
    }
  }

  /** Làm lại với chủ đề mới */
  retryNewTopic(): void {
    this.questions = [];
    this.currentIndex = 0;
    this.customTopic = this.subject?.name ?? '';
    this.errorMessage = '';
    this.quizState = 'topic_select';
  }
}
