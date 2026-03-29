import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-analytics',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="analytics-wrapper">
      <header class="header">
        <h1>Phân tích hệ thống</h1>
      </header>
      
      <div class="charts-grid">
        <div class="chart-card">
          <h3>Tương tác theo môn học</h3>
          <div class="placeholder-chart bar-chart">
            <div *ngFor="let h of [80, 45, 90, 60, 30, 75]" class="bar" [style.height.%]="h"></div>
          </div>
          <div class="labels">
            <span>Toán</span><span>Lý</span><span>Hóa</span><span>Sử</span><span>Địa</span><span>GDCD</span>
          </div>
        </div>

        <div class="chart-card">
          <h3>Điểm Quiz trung bình</h3>
          <div class="placeholder-chart line-chart">
             <!-- Giả lập biểu đồ đường -->
             <svg width="100%" height="150">
               <polyline fill="none" stroke="#10b981" stroke-width="3" points="0,120 50,80 100,100 150,40 200,60" />
             </svg>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .analytics-wrapper { padding: 2rem; }
    .header { margin-bottom: 2rem; }
    .charts-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 2rem; }
    .chart-card { background: white; padding: 2rem; border-radius: 16px; border: 1px solid #e5e7eb; }
    .placeholder-chart { height: 200px; display: flex; align-items: flex-end; justify-content: space-around; padding: 20px; background: #f9fafb; border-radius: 12px; margin-bottom: 1rem; }
    .bar { width: 30px; background: #3b82f6; border-radius: 4px 4px 0 0; transition: height 0.5s; }
    .labels { display: flex; justify-content: space-around; font-size: 0.75rem; color: #6b7280; }
  `]
})
export class AnalyticsComponent implements OnInit {
  ngOnInit(): void {}
}