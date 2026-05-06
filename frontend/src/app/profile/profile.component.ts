import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { AuthService } from '../core/services/auth.service';
import { SubjectService, Subject } from '../core/services/subject.service';
import { Router } from '@angular/router';
import { PvpNotificationBellComponent } from '../core/components/pvp-notification-bell/pvp-notification-bell.component';

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [CommonModule, RouterLink, PvpNotificationBellComponent],
  templateUrl: './profile.component.html',
  styleUrls: ['./profile.component.css']
})
export class ProfileComponent implements OnInit {
  userName: string = 'Người học';
  userEmail: string = 'student@edututor.vn';
  joinDate: string = 'Tháng 3, 2024';
  
  // Stats
  streak: number = 5;
  totalPoints: number = 1250;
  completedLessons: number = 24;
  certificates: number = 2;

  recentActivity = [
    { type: 'lesson', title: 'Hằng đẳng thức đáng nhớ', subject: 'Toán học', date: '2 giờ trước', icon: 'fas fa-book' },
    { type: 'quiz', title: 'Trắc nghiệm Chương 1: Cơ học', subject: 'Vật lý', date: 'Hôm qua', icon: 'fas fa-clipboard-check' },
    { type: 'achievement', title: 'Đạt Streak 5 ngày liên tiếp!', subject: 'Hệ thống', date: 'Hôm qua', icon: 'fas fa-fire' },
    { type: 'lesson', title: 'Cấu tạo nguyên tử', subject: 'Hóa học', date: '2 ngày trước', icon: 'fas fa-flask' }
  ];

  subjects: Subject[] = [];

  private authService = inject(AuthService);
  private subjectService = inject(SubjectService);
  private router = inject(Router);

  ngOnInit(): void {
    this.userName = localStorage.getItem('user_name') || 'Người học';
    this.loadSubjects();
  }

  loadSubjects(): void {
    this.subjectService.getSubjects().subscribe(data => {
      this.subjects = data.slice(0, 3); // Show top 3 tracks
    });
  }

  onQuizSelect(subject?: any): void {
    if (subject?.id) {
      this.router.navigate(['/quiz-practice', subject.id, 0]);
    } else {
      this.router.navigate(['/quiz-practice']);
    }
  }

  getIcon(subjectName: string): string {
    const icons: Record<string, string> = {
      'Toán học': 'fas fa-calculator',
      'Vật lý':   'fas fa-atom',
      'Hóa học':  'fas fa-flask',
      'Sinh học': 'fas fa-dna',
      'Lịch sử':  'fas fa-landmark',
      'Địa lý':   'fas fa-globe-asia',
    };
    return icons[subjectName] || 'fas fa-graduation-cap';
  }

  getIconBg(subjectName: string): string {
    const colors: Record<string, string> = {
      'Toán học': '#ef4444',
      'Vật lý':   '#3b82f6',
      'Hóa học':  '#10b981',
      'Sinh học': '#06b6d4',
      'Lịch sử':  '#f59e0b',
      'Địa lý':   '#8b5cf6',
    };
    return colors[subjectName] || '#5C57D9';
  }
}
