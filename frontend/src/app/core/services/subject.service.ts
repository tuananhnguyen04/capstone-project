import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of, throwError } from 'rxjs';
import { catchError, map } from 'rxjs/operators';

export interface Lesson {
  id: number;
  title: string;
  content: string; // HTML or Markdown content
  exercises?: any[];
}

export interface Subject {
  id: number;
  name: string;
  description: string;
  icon_url: string;
  grade_level?: number; // 10, 11, 12
  chapters?: {
    title: string;
    lessons: Lesson[];
  }[];
}

@Injectable({
  providedIn: 'root'
})
export class SubjectService {
  private apiUrl = 'http://localhost:8000/api/subjects';

  // Mock data for fallback when backend is empty or unavailable
  private mockSubjects: Subject[] = [
    {
      id: 1, name: 'Toán học', grade_level: 12, description: 'Giải tích và Hình học không gian', icon_url: 'fa-calculator',
      chapters: [
        {
          title: 'Chương 1: Ứng dụng đạo hàm',
          lessons: [
            { id: 101, title: 'Bài 1: Tính đơn điệu của hàm số', content: '<h3>Lý thuyết</h3><p>Hàm số y=f(x) đồng biến trên khoảng K nếu f\'(x) ≥ 0...</p>' },
            { id: 102, title: 'Bài 2: Cực trị của hàm số', content: '<h3>Lý thuyết</h3><p>Điểm cực đại, cực tiểu là nơi đạo hàm đổi dấu...</p>' }
          ]
        },
        {
          title: 'Chương 2: Hàm số Lũy thừa, Mũ và Logarit',
          lessons: [
            { id: 103, title: 'Bài 1: Lũy thừa', content: 'Khái niệm về lũy thừa với số mũ hữu tỉ...' }
          ]
        }
      ]
    },
    { 
      id: 2, name: 'Vật lý', grade_level: 12, description: 'Dao động và Sóng cơ học', icon_url: 'fa-atom',
      chapters: [
        {
          title: 'Chương 1: Dao động cơ',
          lessons: [
            { id: 201, title: 'Bài 1: Dao động điều hòa', content: 'Phương trình x = Acos(ωt + φ)...' }
          ]
        }
      ]
    },
    { 
      id: 3, name: 'Hóa học', grade_level: 12, description: 'Este - Lipit và Polymer', icon_url: 'fa-flask',
      chapters: [
        {
          title: 'Chương 1: Este - Lipit',
          lessons: [
            { id: 301, title: 'Bài 1: Este', content: 'Phản ứng este hóa giữa axit và ancol...' }
          ]
        }
      ]
    },
    { 
      id: 4, name: 'Ngữ văn', grade_level: 12, description: 'Văn học hiện đại Việt Nam', icon_url: 'fa-pen-nib',
      chapters: [
        {
          title: 'Văn học Việt Nam từ 1945 đến hết TK XX',
          lessons: [
            { id: 401, title: 'Tác phẩm: Vợ chồng A Phủ', content: 'Phân tích nhân vật Mị và sức sống tiềm tàng...' }
          ]
        }
      ]
    },
    { id: 5, name: 'Tiếng Anh', grade_level: 12, description: 'Global Success - Hệ 10 năm', icon_url: 'fa-language' },
    { id: 6, name: 'Sinh học', grade_level: 12, description: 'Di truyền học và Tiến hóa', icon_url: 'fa-dna' },
    { id: 10, name: 'Toán học', grade_level: 10, description: 'Mệnh đề và Tập hợp', icon_url: 'fa-calculator' },
    { id: 11, name: 'Vật lý', grade_level: 11, description: 'Điện học và Quang hình', icon_url: 'fa-atom' }
  ];

  constructor(private http: HttpClient) {}

  getSubjects(): Observable<Subject[]> {
    return this.http.get<Subject[]>(this.apiUrl).pipe(
      catchError(() => of(this.mockSubjects))
    );
  }

  getSubjectDetail(id: number): Observable<Subject> {
    return this.http.get<Subject>(`${this.apiUrl}/${id}/`).pipe(
      catchError(() => {
        // Find in mock data if backend 404s
        const mock = this.mockSubjects.find(s => s.id === id);
        return mock ? of(mock) : throwError(() => new Error('Subject not found'));
      })
    );
  }
}
