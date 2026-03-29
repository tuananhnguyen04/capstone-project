import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { SubjectService, Subject } from '../core/services/subject.service';
import { AuthService } from '../core/services/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './dashboard.html',
  styleUrls: ['./dashboard.css'],
})
export class Dashboard implements OnInit {
  subjects: Subject[] = [];
  filteredSubjects: Subject[] = [];
  userName: string = 'Người học';
  selectedGrade: number = 12;

  streak: number = 5;
  totalPoints: number = 1250;

  stats = { easy: 12, medium: 7, hard: 3, total: 45 };

  // Fallback demo subjects when backend has no data
  demoSubjects = [
    { name: 'Toán học',  progress: 72 },
    { name: 'Vật lý',    progress: 55 },
    { name: 'Hóa học',   progress: 40 },
    { name: 'Sinh học',  progress: 30 },
    { name: 'Lịch sử',   progress: 60 },
    { name: 'Địa lý',    progress: 45 },
  ];

  private subjectService = inject(SubjectService);
  private authService = inject(AuthService);
  private router = inject(Router);

  ngOnInit(): void {
    this.userName = localStorage.getItem('user_name') || 'Người học';
    this.loadSubjects();
  }

  loadSubjects(): void {
    this.subjectService.getSubjects().subscribe({
      next: (data) => {
        this.subjects = data;
        this.filterByGrade(this.selectedGrade);
      },
      error: (err) => {
        console.error('Lỗi tải môn học:', err);
        // Stay on empty state — demo cards will show
      }
    });
  }

  selectGrade(grade: number): void {
    this.selectedGrade = grade;
    this.filterByGrade(grade);
  }

  filterByGrade(grade: number): void {
    this.filteredSubjects = this.subjects.filter(s => s.grade_level === grade);
  }

  onSubjectSelect(subject: any): void {
    if (subject.id) {
      this.router.navigate(['/chat', subject.id]);
    } else {
      // Fallback for demo subjects
      this.router.navigate(['/chat', 1]);
    }
  }

  onQuizSelect(subject?: any): void {
    const id = subject?.id || (this.subjects.length > 0 ? this.subjects[0].id : 1);
    this.router.navigate(['/quiz', id]);
  }

  logout(): void {
    this.authService.logout();
    this.router.navigate(['/login']);
  }

  getIcon(subjectName: string): string {
    const icons: Record<string, string> = {
      'Toán học': 'fas fa-calculator',
      'Vật lý':   'fas fa-atom',
      'Hóa học':  'fas fa-flask',
      'Sinh học': 'fas fa-dna',
      'Lịch sử':  'fas fa-landmark',
      'Địa lý':   'fas fa-globe-asia',
      'Công dân': 'fas fa-balance-scale',
      'Tin học':  'fas fa-laptop-code',
    };
    return icons[subjectName] || 'fas fa-graduation-cap';
  }

  getIconBg(subjectName: string): string {
    const colors: Record<string, string> = {
      'Toán học': 'linear-gradient(135deg, #ef4444, #f87171)',
      'Vật lý':   'linear-gradient(135deg, #3b82f6, #60a5fa)',
      'Hóa học':  'linear-gradient(135deg, #10b981, #34d399)',
      'Sinh học': 'linear-gradient(135deg, #06b6d4, #22d3ee)',
      'Lịch sử':  'linear-gradient(135deg, #f59e0b, #fbbf24)',
      'Địa lý':   'linear-gradient(135deg, #8b5cf6, #a78bfa)',
      'Công dân': 'linear-gradient(135deg, #ec4899, #f472b6)',
      'Tin học':  'linear-gradient(135deg, #6366f1, #818cf8)',
    };
    return colors[subjectName] || 'linear-gradient(135deg, #5C57D9, #7c3aed)';
  }

  getOverallProgress(): number {
    const done = this.stats.easy + this.stats.medium + this.stats.hard;
    return Math.round((done / this.stats.total) * 100);
  }
}
