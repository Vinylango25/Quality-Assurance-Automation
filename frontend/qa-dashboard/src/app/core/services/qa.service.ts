import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';
import { QASession, Evaluation } from '../models/session.model';

@Injectable({ providedIn: 'root' })
export class QaService {
  constructor(private api: ApiService) {}

  getSessions(filters?: Record<string, any>): Observable<QASession[]> {
    return this.api.get<QASession[]>('/qa/sessions', filters);
  }

  getSession(id: number): Observable<QASession> {
    return this.api.get<QASession>(`/qa/sessions/${id}`);
  }

  getSessionEvaluations(id: number): Observable<Evaluation[]> {
    return this.api.get<Evaluation[]>(`/qa/sessions/${id}/evaluations`);
  }

  getTranscript(id: number): Observable<any> {
    return this.api.get<any>(`/qa/sessions/${id}/transcript`);
  }

  getMomentsViz(id: number): Observable<any> {
    return this.api.get<any>(`/qa/sessions/${id}/moments-viz`);
  }

  getAgents(): Observable<string[]> {
    return this.api.get<string[]>('/qa/agents');
  }

  getSurveys(): Observable<any[]> {
    return this.api.get<any[]>('/qa/surveys');
  }
}
