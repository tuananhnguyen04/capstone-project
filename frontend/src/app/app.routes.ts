import { Routes } from '@angular/router';
import { LoginComponent } from './login/login.component';
import { Dashboard } from './dashboard/dashboard';
import { authGuard } from './core/guards/auth.guard';
import { adminGuard } from './core/guards/admin.guard';
import { RegisterComponent } from './register/register.component';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () => import('./home/home.component').then(m => m.HomeComponent),
    pathMatch: 'full'
  },
  { path: 'login', component: LoginComponent },
  { path: 'register', component: RegisterComponent },
  { path: 'dashboard', loadComponent: () => import('./dashboard/dashboard').then(m => m.Dashboard), canActivate: [authGuard] },
  { path: 'profile', loadComponent: () => import('./profile/profile.component').then(m => m.ProfileComponent), canActivate: [authGuard] },
  { path: 'chat/:id', loadComponent: () => import('./chat/chat.component').then(m => m.ChatComponent), canActivate: [authGuard] },
  { path: 'explore', loadComponent: () => import('./explore/explore.component').then(m => m.ExploreComponent), canActivate: [authGuard] },
  { path: 'quiz-practice/:subjectId/:docId', loadComponent: () => import('./quiz-practice/quiz-practice.component').then(m => m.QuizPracticeComponent), canActivate: [authGuard] },
  { path: 'arena', loadComponent: () => import('./arena/arena.component').then(m => m.ArenaComponent), canActivate: [authGuard] },
  { path: 'pvp', loadChildren: () => import('./pvp/pvp.routes').then(m => m.PVP_ROUTES), canActivate: [authGuard] },
  {
    path: 'admin',
    canActivate: [authGuard, adminGuard],
    children: [
      {
        path: 'dashboard',
        loadComponent: () => import('./admin/admin-dashboard.component/admin-dashboard.component').then(m => m.AdminDashboardComponent)
      },
      {
        path: 'analytics',
        loadComponent: () => import('./admin/analytics.component/analytics.component').then(m => m.AnalyticsComponent)
      },
      {
        path: 'user-management',
        loadComponent: () => import('./admin/user-management/user-management.component').then(m => m.UserManagementComponent)
      },
      { path: '', redirectTo: 'dashboard', pathMatch: 'full' }
    ]
  }
];