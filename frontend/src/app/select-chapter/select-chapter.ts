import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { SubjectService, Subject, Chapter } from '../core/services/subject.service';

@Component({
  selector: 'app-select-chapter',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './select-chapter.html',
  styleUrls: ['./select-chapter.css']
})
export class SelectChapter implements OnInit {
  subject: Subject | null = null;
  chapters: Chapter[] = [];
  isLoading = true;
  subjectId!: number;
  selectedChapterId: number | null = null;

  // Icon map theo thứ tự chương
  chapterIcons = ['📐', '🔬', '⚗️', '🧬', '🗺️', '📊', '🎯', '💡', '🔭', '📚'];

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private subjectService: SubjectService
  ) {}

  ngOnInit(): void {
    this.subjectId = Number(this.route.snapshot.paramMap.get('subjectId'));
    this.loadData();
  }

  loadData() {
    this.isLoading = true;
    this.subjectService.getSubjectDetail(this.subjectId).subscribe({
      next: (sub) => {
        this.subject = sub;
        this.subjectService.getChapters(this.subjectId).subscribe({
          next: (chapters) => {
            this.chapters = chapters.sort((a, b) => a.order_num - b.order_num);
            this.isLoading = false;
          },
          error: () => this.isLoading = false
        });
      },
      error: () => this.isLoading = false
    });
  }

  getChapterIcon(index: number): string {
    return this.chapterIcons[index % this.chapterIcons.length];
  }

  onSelectChapter(chapterId: number) {
    this.selectedChapterId = chapterId;
    // Chuyển đến trang làm Test theo Chương
    setTimeout(() => {
      this.router.navigate(['/chapter-test', this.subjectId, chapterId]);
    }, 300);
  }

  goBack() {
    this.router.navigate(['/select-subject']);
  }
}
