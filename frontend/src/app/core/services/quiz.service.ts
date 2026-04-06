import { Injectable, inject, PLATFORM_ID } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { getBackendUrl } from '../utils/api-base.util';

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
  private platformId = inject(PLATFORM_ID);

  private get apiUrl(): string {
    return `${getBackendUrl(this.platformId)}/api/quiz`;
  }

  constructor(private http: HttpClient) {}

  getQuizzes(subjectId?: number): Observable<Quiz[]> {
    const url = subjectId ? `${this.apiUrl}/?subject_id=${subjectId}` : this.apiUrl + '/';
    return this.http.get<Quiz[]>(url);
  }

  getQuizDetail(quizId: number): Observable<Quiz> {
    return this.http.get<Quiz>(`${this.apiUrl}/${quizId}/`);
  }

  submitQuiz(submission: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/submit/`, submission);
  }
}
