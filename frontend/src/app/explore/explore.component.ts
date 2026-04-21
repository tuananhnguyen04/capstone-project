import { Component, OnInit, inject, PLATFORM_ID } from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { RouterLink } from '@angular/router';
import { GamificationService, DailyQuest, LeaderboardEntry } from '../core/services/gamification.service';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-explore',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  templateUrl: './explore.component.html',
  styleUrls: ['./explore.component.css']
})
export class ExploreComponent implements OnInit {
  private platformId = inject(PLATFORM_ID);
  private gamificationService = inject(GamificationService);

  quests: DailyQuest[] = [];
  leaderboard: LeaderboardEntry[] = [];
  badges: any[] = [];
  
  selectedQuest: DailyQuest | null = null;
  showQuestModal: boolean = false;
  selectedAnswer: string = '';
  questResult: any = null;
  loading: boolean = false;

  ngOnInit(): void {
    if (isPlatformBrowser(this.platformId)) {
      this.loadData();
    }
  }

  loadData(): void {
    this.gamificationService.getDailyQuests().subscribe({
      next: (q) => this.quests = q,
      error: (err) => console.error("Lỗi tải nhiệm vụ:", err)
    });
    
    this.gamificationService.getLeaderboard().subscribe({
      next: (l) => this.leaderboard = l,
      error: (err) => console.error("Lỗi tải bảng xếp hạng:", err)
    });

    this.gamificationService.getBadges().subscribe({
      next: (b) => this.badges = b,
      error: (err) => console.error("Lỗi tải huy hiệu:", err)
    });
  }

  getQuest(subjectName: string): DailyQuest | undefined {
    return this.quests.find(q => q.subject_name === subjectName);
  }

  openQuest(subjectName?: string): void {
    if (subjectName) {
      this.selectedQuest = this.getQuest(subjectName) || null;
    } else {
      this.selectedQuest = this.quests[0] || null;
    }

    if (this.selectedQuest) {
      this.showQuestModal = true;
      this.selectedAnswer = '';
      this.questResult = null;
    }
  }

  submitQuest(): void {
    if (!this.selectedQuest || !this.selectedAnswer) return;
    
    this.loading = true;
    this.gamificationService.submitQuest(this.selectedQuest.id, this.selectedAnswer).subscribe({
      next: (res) => {
        this.questResult = res;
        this.loading = false;
        if (res.status === 'correct' && this.selectedQuest) {
          this.selectedQuest.completed = true;
          this.loadData(); // Tải lại để cập nhật bảng xếp hạng
        }
      },
      error: (err) => {
        console.error("Lỗi nộp bài:", err);
        this.loading = false;
      }
    });
  }

  closeModal(): void {
    this.showQuestModal = false;
    this.questResult = null;
    this.selectedAnswer = '';
  }
}
