import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-admin-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <div class="admin-wrapper">
      <header class="admin-header">
        <h1>Bảng điều khiển Quản trị</h1>
        <div class="admin-actions">
           <button class="btn-refresh"><i class="fas fa-sync"></i> Làm mới</button>
        </div>
      </header>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="icon users"><i class="fas fa-users"></i></div>
          <div class="data">
            <span class="label">Tổng học sinh</span>
            <span class="value">1,248</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="icon quizzes"><i class="fas fa-tasks"></i></div>
          <div class="data">
            <span class="label">Lượt làm Quiz</span>
            <span class="value">452</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="icon chat"><i class="fas fa-comments"></i></div>
          <div class="data">
            <span class="label">Tin nhắn AI</span>
            <span class="value">8,920</span>
          </div>
        </div>
      </div>

      <div class="recent-activities">
        <h3>Hoạt động gần đây</h3>
        <table class="admin-table">
          <thead>
            <tr>
              <th>Người dùng</th>
              <th>Hành động</th>
              <th>Thời gian</th>
              <th>Trạng thái</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>nguyenvan_a</td>
              <td>Hoàn thành Quiz: Toán học</td>
              <td>10 phút trước</td>
              <td><span class="tag success">Thành công</span></td>
            </tr>
            <tr>
              <td>lethi_b</td>
              <td>Đặt câu hỏi cho AI (Vật lý)</td>
              <td>1 giờ trước</td>
              <td><span class="tag info">Đã trả lời</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  `,
  styles: [`
    .admin-wrapper { padding: 2rem; }
    .admin-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; }
    .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin-bottom: 3rem; }
    .stat-card { background: white; padding: 1.5rem; border-radius: 12px; display: flex; gap: 1rem; border: 1px solid #e5e7eb; }
    .icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white; }
    .users { background: #3b82f6; }
    .quizzes { background: #10b981; }
    .chat { background: #f59e0b; }
    .label { display: block; color: #6b7280; font-size: 0.875rem; }
    .value { font-size: 1.5rem; font-weight: 800; color: #111827; }
    .admin-table { width: 100%; border-collapse: collapse; background: white; border-radius: 12px; overflow: hidden; border: 1px solid #e5e7eb; }
    .admin-table th, .admin-table td { padding: 1rem; text-align: left; border-bottom: 1px solid #f3f4f6; }
    .tag { padding: 4px 8px; border-radius: 4px; font-size: 0.75rem; font-weight: 700; }
    .tag.success { background: #dcfce7; color: #166534; }
    .tag.info { background: #e0e7ff; color: #4338ca; }
  `]
})
export class AdminDashboardComponent implements OnInit {
  ngOnInit(): void {}
}