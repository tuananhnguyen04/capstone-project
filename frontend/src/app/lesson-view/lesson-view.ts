import { Component, OnInit, inject, PLATFORM_ID, ViewChild } from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { LearningPathService, LearningPath, LearningPathItem } from '../core/services/learning-path.service';
import { SubjectService, Subject, TeacherDocument } from '../core/services/subject.service';
import { ChatComponent } from '../chat/chat.component';
import { DomSanitizer, SafeResourceUrl } from '@angular/platform-browser';

@Component({
  selector: 'app-lesson-view',
  standalone: true,
  imports: [CommonModule, RouterLink, ChatComponent],
  templateUrl: './lesson-view.html',
  styleUrls: ['./lesson-view.css']
})
export class LessonView implements OnInit {
  @ViewChild(ChatComponent) chatComponent!: ChatComponent;

  pathId!: number;
  itemId!: number;
  learningPath: LearningPath | null = null;
  currentItem: LearningPathItem | null = null;
  
  isLoading = true;
  isCompleting = false;
  
  // UI State
  isSidebarCollapsed = false;
  showPdf = false;
  activeStep = 1; // Phương pháp học hiện tại (1-3)
  
  subject: Subject | null = null;
  selectedDocument: TeacherDocument | null = null;
  safePdfUrl: SafeResourceUrl | null = null;

  private platformId = inject(PLATFORM_ID);
  private subjectService = inject(SubjectService);
  private sanitizer = inject(DomSanitizer);

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private learningPathService: LearningPathService
  ) {}

  ngOnInit(): void {
    this.pathId = Number(this.route.snapshot.paramMap.get('pathId'));
    this.itemId = Number(this.route.snapshot.paramMap.get('itemId'));
    
    if (isPlatformBrowser(this.platformId)) {
      this.loadData();
    } else {
      this.isLoading = false;
    }
  }

  loadData() {
    this.isLoading = true;
    this.learningPathService.getLearningPathDetail(this.pathId).subscribe({
      next: (res) => {
        this.learningPath = res;
        this.currentItem = res.items.find(i => i.id === this.itemId) || null;
        
        if (this.learningPath?.subject) {
          this.loadSubjectDetails(this.learningPath.subject);
        } else {
          this.isLoading = false;
        }
      },
      error: (err) => {
        console.error('Failed to load lesson context', err);
        this.isLoading = false;
      }
    });
  }

  loadSubjectDetails(subjectId: number) {
    this.subjectService.getSubjectDetail(subjectId).subscribe({
      next: (res) => {
        this.subject = res;
        
        if (res.documents && res.documents.length > 0) {
          this.selectedDocument = res.documents[0];
          if (this.selectedDocument.pdf_file) {
            let url = this.selectedDocument.pdf_file;
            if (!url.startsWith('http')) {
              const backendUrl = 'http://localhost:8000';
              const cleanPath = url.startsWith('/') ? url : `/${url}`;
              const mediaPath = cleanPath.startsWith('/media') ? cleanPath : `/media${cleanPath}`;
              url = `${backendUrl}${mediaPath}`;
            }
            this.safePdfUrl = this.sanitizer.bypassSecurityTrustResourceUrl(url);
          }
        }

        this.isLoading = false;
      },
      error: (err) => {
        console.error('Error loading subject details', err);
        this.isLoading = false;
      }
    });
  }

  // ── UI Actions ──

  toggleSidebar() {
    this.isSidebarCollapsed = !this.isSidebarCollapsed;
  }

  togglePdf() {
    this.showPdf = !this.showPdf;
  }

  /**
   * Gửi gợi ý nhanh vào AI Chat thông qua ViewChild.
   * ChatComponent có property `newMessage` và method `sendMessage()`.
   */
  sendQuickPrompt(prompt: string) {
    if (!this.chatComponent) return;
    
    // Đặt nội dung vào input chat rồi gửi
    this.chatComponent.newMessage = prompt;
    this.chatComponent.sendMessage();
    
    // Cập nhật activeStep dựa trên hành vi
    if (prompt.includes('ví dụ') || prompt.includes('Bài tập') || prompt.includes('bài tập')) {
      this.activeStep = 2;
    } else {
      this.activeStep = Math.max(this.activeStep, 1);
    }
  }

  // ── Context for AI Tutor ──

  get lessonContext(): string {
    if (!this.currentItem) return '';
    const name = this.currentItem.lesson_title || 
                 this.currentItem.quiz_title || 
                 this.currentItem.chapter_name || 
                 'Kiến thức bổ trợ';
    
    const mastery = this.currentItem.mastery_level || 'UNKNOWN';
    
    let diagnosis = '';
    if (mastery === 'RED') diagnosis = ` [CHẨN ĐOÁN: Bạn đang hổng kiến thức phần này nặng, hãy giảng giải cực kỳ chi tiết và chậm rãi cho tôi]`;
    else if (mastery === 'YELLOW') diagnosis = ` [CHẨN ĐOÁN: Bạn đã biết sơ qua nhưng còn nhầm lẫn, hãy tập trung vào các ví dụ thực tế và mẹo làm bài]`;
    
    const errorsList = (this.currentItem as any).error_tags || [];
    let errors = '';
    if (errorsList.length > 0) {
      errors = `\n\n[LỖI SAI TỪ BÀI KIỂM TRA TRƯỚC ĐÓ]\nTrong bài đánh giá đầu vào, tôi đã làm sai các vấn đề sau thuộc phần này:\n`;
      errorsList.forEach((err: string) => errors += `- ${err}\n`);
      errors += `\nNHIỆM VỤ CỦA AI: Bạn PHẢI MỞ ĐẦU bằng việc nhắc lại những lỗi sai này, chỉ ra vì sao tôi sai, và tập trung dạy lại chính xác những phần kiến thức tôi bị hổng đó trước khi đi vào lý thuyết chung.`;
    }
    
    const feedback = this.learningPath?.ai_feedback ? ` [Đánh giá tổng quan: ${this.learningPath.ai_feedback}]` : '';
    
    return `Tôi đang học bài "${name}" trong lộ trình học môn ${this.learningPath?.subject_name}.${diagnosis}${feedback}${errors}\n\nHãy bắt đầu giảng giải cho tôi kiến thức này một cách cá nhân hóa theo phương pháp Socratic, bám sát NHIỆM VỤ CỦA AI ở trên.`;
  }

  // ── Navigation ──

  completeLesson() {
    if (this.isCompleting) return;
    this.isCompleting = true;
    this.activeStep = 3; // Đánh dấu bước cuối
    this.learningPathService.completeItem(this.itemId).subscribe({
      next: () => {
        this.isCompleting = false;
        this.router.navigate(['/learning-path', this.pathId]);
      },
      error: () => {
        this.isCompleting = false;
        alert('Lỗi khi đánh dấu hoàn thành bài học');
      }
    });
  }

  goToChapterTest() {
    const chapterId = this.currentItem?.chapter_id;
    const subjectId = this.learningPath?.subject;

    if (chapterId && subjectId) {
      this.router.navigate(['/chapter-test', subjectId, chapterId]);
    } else if (subjectId) {
      this.router.navigate(['/select-chapter', subjectId]);
    }
  }
}
