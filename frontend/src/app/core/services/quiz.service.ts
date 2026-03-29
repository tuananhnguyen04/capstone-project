import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of, throwError } from 'rxjs';
import { catchError } from 'rxjs/operators';

export interface Option {
  id: number;
  option_text: string;
  is_correct?: boolean;
}

export interface Question {
  id: number;
  question_text: string;
  question_type: string;
  order_num: number;
  options?: Option[];
}

export interface Quiz {
  id: number;
  subject: number;
  title: string;
  description: string;
  difficulty: 'Dễ' | 'Trung-bình' | 'Khó';
  questions: Question[];
  created_at?: string;
}

@Injectable({
  providedIn: 'root'
})
export class QuizService {
  private apiUrl = 'http://localhost:8000/api/quiz';

  private mockQuizzes: Quiz[] = [
    {
      id: 1,
      subject: 1,
      title: 'Kiểm tra 15p: Đạo hàm và Ứng dụng',
      description: 'Luyện tập các bài toán về tính đơn điệu và cực trị hàm số đa thức.',
      difficulty: 'Trung-bình',
      created_at: new Date().toISOString(),
      questions: [
        {
          id: 1, question_text: 'Đạo hàm của hàm số y = x^2 là gì?', question_type: 'multiple_choice', order_num: 1,
          options: [
            { id: 1, option_text: '2x', is_correct: true },
            { id: 2, option_text: 'x', is_correct: false },
            { id: 3, option_text: '2', is_correct: false }
          ]
        }
      ]
    },
    {
      id: 2,
      subject: 1,
      title: 'Ôn tập chương 1: Giải tích 12',
      description: 'Tổng hợp kiến thức về đồ thị hàm số và các bài toán thực tế.',
      difficulty: 'Khó',
      created_at: new Date().toISOString(),
      questions: []
    }
  ];

  constructor(private http: HttpClient) {}

  getQuizzes(subjectId?: number): Observable<Quiz[]> {
    const url = subjectId ? `${this.apiUrl}/?subject_id=${subjectId}` : this.apiUrl + '/';
    return this.http.get<Quiz[]>(url).pipe(
      catchError(() => {
        const filtered = subjectId ? this.mockQuizzes.filter(q => q.subject === subjectId) : this.mockQuizzes;
        return of(filtered);
      })
    );
  }

  getQuizDetail(quizId: number): Observable<Quiz> {
    return this.http.get<Quiz>(`${this.apiUrl}/${quizId}/`).pipe(
      catchError(() => {
        const mock = this.mockQuizzes.find(q => q.id === quizId);
        return mock ? of(mock) : throwError(() => new Error('Quiz not found'));
      })
    );
  }

  submitQuiz(submission: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/submit/`, submission).pipe(
      catchError(() => of({ status: 'success', score: 10, message: 'Mock submission successful' }))
    );
  }
}
