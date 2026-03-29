import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { QuizService, Quiz } from '../core/services/quiz.service';
import { SubjectService, Subject } from '../core/services/subject.service';

@Component({
  selector: 'app-quiz-list',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="quiz-browser">
      <!-- Consistent Mini Header -->
      <nav class="navbar-mini">
        <div class="nav-container-mini">
          <div class="logo-mini" routerLink="/dashboard">
            <i class="fas fa-graduation-cap"></i> AI Tutor
          </div>
          <div class="breadcrumb-mini">
            <i class="fas fa-chevron-right separator"></i>
            <span>{{ subject?.name }}</span>
            <i class="fas fa-chevron-right separator"></i>
            <span class="active-node">Trắc nghiệm kiến thức</span>
          </div>
          <div class="nav-links-mini">
            <a routerLink="/dashboard">Học tập</a>
            <a href="#">Khám phá</a>
            <a href="#">Cộng đồng</a>
            <a (click)="loadQuizzes(subject?.id || 1)" class="active">Quiz</a>
          </div>
          <div class="nav-tools-mini">
            <button class="btn-tool-mini" routerLink="/dashboard"><i class="fas fa-times"></i> Đóng</button>
          </div>
        </div>
      </nav>

      <div class="main-content">
        <header class="page-header">
          <div class="header-content">
            <div class="subject-tag">Lớp {{ subject?.grade_level }} · {{ subject?.name }}</div>
            <h1>Danh sách bài trắc nghiệm</h1>
            <p>Kiểm tra mức độ thành thạo của bạn với các bài tập được thiết kế riêng cho chương trình phổ thông.</p>
          </div>
        </header>

        <section class="quizzes-section">
          <div class="quiz-grid" *ngIf="quizzes.length > 0; else emptyState">
            <div *ngFor="let quiz of quizzes" class="quiz-card" [routerLink]="['/quiz/take', quiz.id]">
              <div class="quiz-card-header">
                <div class="difficulty-hex" [ngClass]="quiz.difficulty">
                  <i class="fas fa-bolt"></i>
                </div>
                <div class="quiz-meta">
                  <span class="difficulty-label">{{ quiz.difficulty }}</span>
                  <span class="date">{{ quiz.created_at | date:'dd/MM/yyyy' }}</span>
                </div>
              </div>
              
              <div class="quiz-body">
                <h3>{{ quiz.title }}</h3>
                <p>{{ quiz.description || 'Bài tập ôn luyện kiến thức tổng hợp.' }}</p>
              </div>

              <div class="quiz-footer">
                <span class="question-count"><i class="far fa-file-alt"></i> 10 câu hỏi</span>
                <button class="btn-start">Làm bài <i class="fas fa-arrow-right"></i></button>
              </div>
            </div>
          </div>

          <ng-template #emptyState>
             <div class="empty-box">
                <div class="empty-icon"><i class="fas fa-search"></i></div>
                <h3>Chưa có bài tập nào</h3>
                <p>Chúng tôi đang cập nhật bộ câu hỏi cho môn {{ subject?.name }}. Hãy quay lại sau nhé!</p>
                <button class="btn-primary" routerLink="/dashboard">Quay lại Dashboard</button>
             </div>
          </ng-template>
        </section>
      </div>
    </div>
  `,
  styles: [`
    .quiz-browser { min-height: 100vh; background: #F0F3F8; }
    
    /* Mini Navbar */
    .navbar-mini { background: white; border-bottom: 2px solid #5C57D9; height: 52px; display: flex; align-items: center; z-index: 100; box-shadow: 0 1px 4px rgba(0,0,0,0.05); }
    .nav-container-mini { width: 100%; padding: 0 24px; display: flex; align-items: center; gap: 16px; }
    .logo-mini { font-weight: 800; color: #1B1E32; font-size: 1.1rem; cursor: pointer; display: flex; align-items: center; gap: 6px; }
    .logo-mini i { color: #5C57D9; }
    .breadcrumb-mini { display: flex; align-items: center; gap: 10px; font-size: 0.875rem; color: #5C677D; }
    .separator { font-size: 0.75rem; opacity: 0.4; }
    .active-node { font-weight: 700; color: #1B1E32; }
    .nav-links-mini { display: flex; gap: 20px; margin-left: 20px; }
    .nav-links-mini a { text-decoration: none; color: #5C677D; font-weight: 700; font-size: 0.85rem; cursor: pointer; transition: color 0.2s; }
    .nav-links-mini a:hover, .nav-links-mini a.active { color: #5C57D9; }
    .nav-tools-mini { margin-left: auto; }
    .btn-tool-mini { background: #ebe9ff; color: #5C57D9; border: none; padding: 6px 14px; border-radius: 6px; font-weight: 700; font-size: 0.8rem; cursor: pointer; }

    .main-content { max-width: 1200px; margin: 0 auto; padding: 40px 24px; }
    .page-header { margin-bottom: 40px; }
    .subject-tag { font-size: 0.85rem; font-weight: 700; color: #5C57D9; text-transform: uppercase; margin-bottom: 8px; }
    .page-header h1 { font-size: 2.2rem; font-weight: 800; color: #1B1E32; margin: 0 0 12px; }
    .page-header p { color: #5C677D; font-size: 1rem; max-width: 600px; }

    /* Quiz Grid */
    .quiz-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; }
    .quiz-card { background: white; border-radius: 16px; border: 1px solid #D8E1EB; padding: 24px; cursor: pointer; transition: all 0.2s; box-shadow: 0 2px 8px rgba(27,30,50,0.06); }
    .quiz-card:hover { border-color: #5C57D9; transform: translateY(-3px); box-shadow: 0 8px 20px rgba(92,87,217,0.12); }

    .quiz-card-header { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
    .difficulty-hex { width: 36px; height: 36px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-size: 0.9rem; }
    .difficulty-hex.Dễ { background: #10b981; }
    .difficulty-hex.Trung-bình { background: #f59e0b; }
    .difficulty-hex.Khó { background: #ef4444; }

    .quiz-meta { display: flex; flex-direction: column; }
    .difficulty-label { font-size: 0.75rem; font-weight: 800; text-transform: uppercase; }
    .date { font-size: 0.75rem; color: #5C677D; }

    .quiz-body h3 { font-size: 1.1rem; font-weight: 800; color: #1B1E32; margin: 0 0 8px; }
    .quiz-body p { font-size: 0.875rem; color: #5C677D; line-height: 1.5; margin-bottom: 20px; }

    .quiz-footer { border-top: 1px solid #F0F3F8; padding-top: 16px; display: flex; align-items: center; justify-content: space-between; }
    .question-count { font-size: 0.8rem; font-weight: 600; color: #5C677D; display: flex; align-items: center; gap: 6px; }
    .btn-start { background: #5C57D9; color: white; border: none; padding: 8px 16px; border-radius: 8px; font-weight: 700; font-size: 0.85rem; cursor: pointer; display: flex; align-items: center; gap: 6px; }

    .empty-box { text-align: center; padding: 60px; background: white; border-radius: 16px; border: 1px dashed #D8E1EB; }
    .empty-icon { font-size: 3rem; color: #D8E1EB; margin-bottom: 20px; }
    .btn-primary { background: #5C57D9; color: white; border: none; padding: 12px 24px; border-radius: 8px; font-weight: 700; cursor: pointer; margin-top: 20px; }
  `]
})
export class QuizListComponent implements OnInit {
  quizzes: Quiz[] = [];
  subject: Subject | null = null;
  private quizService = inject(QuizService);
  private subjectService = inject(SubjectService);
  private route = inject(ActivatedRoute);

  ngOnInit(): void {
    const subjectId = this.route.snapshot.paramMap.get('subjectId');
    if (subjectId) {
      this.loadQuizzes(Number(subjectId));
      this.subjectService.getSubjectDetail(Number(subjectId)).subscribe(s => this.subject = s);
    }
  }

  loadQuizzes(id: number): void {
    this.quizService.getQuizzes(id).subscribe(data => this.quizzes = data);
  }
}
