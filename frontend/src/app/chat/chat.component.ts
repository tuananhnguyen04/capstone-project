import { Component, OnInit, inject, ViewChild, ElementRef, AfterViewChecked, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { ChatService } from '../core/services/chat.service';
import { SubjectService, Subject, Lesson } from '../core/services/subject.service';

// Extend window to access marked.js from CDN
declare const marked: any;

export interface ChatMessage {
  id?: number;
  subject: number;
  role: 'user' | 'assistant';
  content: string;
  safeHtml?: SafeHtml;
  created_at?: string;
}

@Component({
  selector: 'app-chat',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.css']
})
export class ChatComponent implements OnInit, AfterViewChecked {
  @ViewChild('scrollContainer') private scrollContainer!: ElementRef;
  @ViewChild('messageInput') private messageInput!: ElementRef;

  messages: ChatMessage[] = [];
  newMessage: string = '';
  subject: Subject | null = null;
  selectedLesson: Lesson | null = null;
  isLoading: boolean = false;
  private shouldScroll = false;

  private chatService = inject(ChatService);
  private subjectService = inject(SubjectService);
  private route = inject(ActivatedRoute);
  private sanitizer = inject(DomSanitizer);
  private cdr = inject(ChangeDetectorRef);

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id');
    if (id) {
      this.loadSubject(Number(id));
    }
  }

  ngAfterViewChecked() {
    if (this.shouldScroll) {
      this.scrollToBottom();
      this.shouldScroll = false;
    }
  }

  loadSubject(id: number): void {
    this.subjectService.getSubjectDetail(id).subscribe((result: Subject) => {
      // setTimeout defers the state update to AFTER the current change detection cycle,
      // preventing the NG0100 ExpressionChangedAfterItHasBeenCheckedError.
      setTimeout(() => {
        this.subject = result;
        if (result.chapters && result.chapters.length > 0 && result.chapters[0].lessons.length > 0) {
          this.selectLesson(result.chapters[0].lessons[0]);
        }
      }, 0);
    });
  }

  selectLesson(lesson: Lesson): void {
    this.selectedLesson = lesson;
    this.messages = [];
    this.isLoading = false;
    
    // [FIX #1] Load history from Django when switching lessons
    if (this.subject) {
      this.chatService.getChatHistory(this.subject.id).subscribe({
        next: (history: ChatMessage[]) => {
          this.messages = history.map(m => ({
            ...m,
            safeHtml: this.parseMarkdown(m.content)
          }));
          this.shouldScroll = true;
          this.cdr.detectChanges();
        },
        error: (err) => console.error('Failed to load chat history', err)
      });
    }

    setTimeout(() => {
      this.messageInput?.nativeElement?.focus();
    }, 100);
  }

  /** Convert Markdown string to sanitized HTML */
  private parseMarkdown(text: string): SafeHtml {
    try {
      // Use marked.js if available (from CDN)
      const html = typeof marked !== 'undefined'
        ? marked.parse(text, { breaks: true, gfm: true })
        : text.replace(/\n/g, '<br>');
      return this.sanitizer.bypassSecurityTrustHtml(html as string);
    } catch {
      return this.sanitizer.bypassSecurityTrustHtml(text.replace(/\n/g, '<br>'));
    }
  }

  sendMessage(): void {
    if (!this.newMessage.trim() || !this.subject || this.isLoading) return;

    const userMsg: ChatMessage = {
      subject: this.subject.id,
      role: 'user',
      content: this.newMessage,
      safeHtml: this.sanitizer.bypassSecurityTrustHtml(this.newMessage)
    };

    this.messages.push(userMsg);
    const text = this.newMessage;
    this.newMessage = '';
    this.isLoading = true;
    this.shouldScroll = true;

    // Create a placeholder for the AI response
    const assistantMsg: ChatMessage = {
      subject: this.subject.id,
      role: 'assistant',
      content: '',
      safeHtml: this.sanitizer.bypassSecurityTrustHtml('')
    };
    this.messages.push(assistantMsg);

    // Build the lesson context for the AI
    const lessonContext = this.selectedLesson
      ? `[Bài học: ${this.selectedLesson.title}] ${text}`
      : text;

    // Build prior chat history (exclude the placeholder we just added)
    const historyForApi = this.messages.slice(0, -2).map(m => ({
      role: m.role === 'user' ? 'human' : 'ai',
      content: m.content
    }));

    this.chatService.getChatStream(
      lessonContext,
      1, // student_id — will come from AuthService later
      this.subject.name,
      historyForApi
    ).subscribe({
      next: (event: any) => {
        if (event.type === 'token') {
          assistantMsg.content += event.content;
          // Re-parse Markdown on every chunk (debounced-like via CD)
          assistantMsg.safeHtml = this.parseMarkdown(assistantMsg.content);
          this.shouldScroll = true;
          this.cdr.detectChanges();
        } else if (event.type === 'tool_start') {
          // Show a temporary "thinking" message while tool executes
          if (!assistantMsg.content) {
            assistantMsg.content = `_${event.content}_`;
            assistantMsg.safeHtml = this.parseMarkdown(assistantMsg.content);
            this.cdr.detectChanges();
          }
        } else if (event.type === 'error') {
          assistantMsg.content = `❌ Lỗi: ${event.content}`;
          assistantMsg.safeHtml = this.parseMarkdown(assistantMsg.content);
          this.isLoading = false;
          this.cdr.detectChanges();
        } else if (event.type === 'done') {
          this.isLoading = false;
          assistantMsg.safeHtml = this.parseMarkdown(assistantMsg.content);
          this.shouldScroll = true;
          this.cdr.detectChanges();

          // [FIX #1] Persist to Django
          if (this.subject) {
            this.chatService.saveChatPair(
              this.subject.id,
              text, // The original user message text
              assistantMsg.content // The full AI response content
            ).subscribe({
              next: () => console.log('Chat history persisted to Django'),
              error: (err) => console.error('Failed to persist chat history', err)
            });
          }
        }
      },
      error: (err: any) => {
        this.isLoading = false;
        assistantMsg.content = '❌ Không thể kết nối với AI Service. Vui lòng thử lại.';
        assistantMsg.safeHtml = this.parseMarkdown(assistantMsg.content);
        console.error('Chat stream error:', err);
        this.cdr.detectChanges();
      },
      complete: () => {
        this.isLoading = false;
        this.cdr.detectChanges();
      }
    });
  }

  clearChat(): void {
    this.messages = [];
  }

  private scrollToBottom(): void {
    try {
      this.scrollContainer.nativeElement.scrollTop = this.scrollContainer.nativeElement.scrollHeight;
    } catch (err) {}
  }
}
