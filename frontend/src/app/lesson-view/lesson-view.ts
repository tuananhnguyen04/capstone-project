import { Component, OnInit, inject, PLATFORM_ID } from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { LearningPathService, LearningPath, LearningPathItem } from '../core/services/learning-path.service';
import { SubjectService, Subject, TeacherDocument } from '../core/services/subject.service';
import { ChatComponent } from '../chat/chat.component';
import { DomSanitizer, SafeResourceUrl } from '@angular/platform-browser';

declare const mermaid: any;

@Component({
  selector: 'app-lesson-view',
  standalone: true,
  imports: [CommonModule, RouterLink, ChatComponent],
  templateUrl: './lesson-view.html',
  styleUrls: ['./lesson-view.css']
})
export class LessonView implements OnInit {
  pathId!: number;
  itemId!: number;
  learningPath: LearningPath | null = null;
  currentItem: LearningPathItem | null = null;
  
  isLoading = true;
  isCompleting = false;
  
  subject: Subject | null = null;
  selectedDocument: TeacherDocument | null = null;
  safePdfUrl: SafeResourceUrl | null = null;
  mindmapCode: string = '';
  viewMode: 'mindmap' | 'pdf' = 'mindmap';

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
        
        // [NEW] Tải thêm tài liệu môn học để hiển thị trực quan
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
        
        // [FIX] Khôi phục logic tải PDF để dùng cho Tab Sách giáo khoa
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

        this.generateMindmap();
        this.isLoading = false;
        
        if (isPlatformBrowser(this.platformId)) {
          setTimeout(() => this.renderMermaid(), 500);
        }
      },
      error: (err) => {
        console.error('Error loading subject details', err);
        this.isLoading = false;
      }
    });
  }

  setViewMode(mode: 'mindmap' | 'pdf') {
    this.viewMode = mode;
    if (mode === 'mindmap') {
      setTimeout(() => this.renderMermaid(), 100);
    }
  }

  generateMindmap() {
    const title = this.currentItem?.lesson_title || this.currentItem?.quiz_title || 'Bài học';
    // Logic tạo code mermaid mindmap cơ bản
    this.mindmapCode = `mindmap
  root((${title}))
    Kiến thức trọng tâm
      Định nghĩa
      Ứng dụng
    Thành phần chính
      Phần 1
      Phần 2
    Ghi nhớ
      Lưu ý quan trọng
`;
  }

  renderMermaid() {
    if (typeof mermaid !== 'undefined') {
      try {
        mermaid.init(undefined, '.mermaid');
      } catch (e) {
        console.error('Mermaid init error', e);
      }
    }
  }

  get lessonContext(): string {
    if (!this.currentItem) return '';
    const name = this.currentItem.lesson_title || this.currentItem.quiz_title || '';
    const feedback = this.learningPath?.ai_feedback ? ` [Đánh giá từ Pre-test: ${this.learningPath.ai_feedback}]` : '';
    
    return `Tôi đang học bài "${name}" trong lộ trình học môn ${this.learningPath?.subject_name}.${feedback} Hãy bắt đầu giảng giải cho tôi kiến thức này một cách cá nhân hóa.`;
  }

  completeLesson() {
    if (this.isCompleting) return;
    this.isCompleting = true;
    this.learningPathService.completeItem(this.itemId).subscribe({
      next: (res) => {
        this.isCompleting = false;
        // Quay lại trang lộ trình
        this.router.navigate(['/learning-path', this.pathId]);
      },
      error: () => {
        this.isCompleting = false;
        alert('Lỗi khi đánh dấu hoàn thành bài học');
      }
    });
  }
}
