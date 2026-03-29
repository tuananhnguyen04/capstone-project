import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-user-management',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="user-mgmt-wrapper">
      <header class="header">
        <h1>Quản lý người dùng</h1>
        <button class="btn-add"><i class="fas fa-plus"></i> Thêm người mới</button>
      </header>

      <div class="table-container">
        <table class="user-table">
          <thead>
            <tr>
              <th>Họ tên</th>
              <th>Email</th>
              <th>Vai trò</th>
              <th>Ngày tham gia</th>
              <th>Hành động</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let user of mockUsers">
              <td>{{ user.name }}</td>
              <td>{{ user.email }}</td>
              <td><span class="role-badge" [ngClass]="user.role">{{ user.role }}</span></td>
              <td>{{ user.joinedAt }}</td>
              <td>
                <button class="btn-icon edit"><i class="fas fa-edit"></i></button>
                <button class="btn-icon delete"><i class="fas fa-trash"></i></button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  `,
  styles: [`
    .user-mgmt-wrapper { padding: 2rem; }
    .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; }
    .btn-add { background: #1a56db; color: white; padding: 10px 20px; border-radius: 8px; border: none; font-weight: 600; cursor: pointer; }
    .table-container { background: white; border-radius: 12px; border: 1px solid #e5e7eb; overflow: hidden; }
    .user-table { width: 100%; border-collapse: collapse; }
    .user-table th, .user-table td { padding: 1.25rem; text-align: left; border-bottom: 1px solid #f3f4f6; }
    .role-badge { padding: 4px 8px; border-radius: 6px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; }
    .role-badge.admin { background: #fee2e2; color: #991b1b; }
    .role-badge.user { background: #e0e7ff; color: #4338ca; }
    .btn-icon { background: none; border: none; font-size: 1rem; cursor: pointer; margin-right: 0.5rem; }
    .edit { color: #3b82f6; }
    .delete { color: #ef4444; }
  `]
})
export class UserManagementComponent implements OnInit {
  mockUsers = [
    { name: 'Admin Hệ Thống', email: 'admin@edututor.ai', role: 'admin', joinedAt: '2026-01-01' },
    { name: 'Nguyễn Văn A', email: 'vana@gmail.com', role: 'user', joinedAt: '2026-03-20' },
    { name: 'Trần Thị B', email: 'thib@gmail.com', role: 'user', joinedAt: '2026-03-25' }
  ];
  ngOnInit(): void {}
}