import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';

@Injectable({ providedIn: 'root' })
export class AgentsService {
  constructor(private api: ApiService) {}

  getSummary(filters?: Record<string, any>): Observable<any> {
    return this.api.get<any>('/agents/summary', filters);
  }

  getList(page = 0, pageSize = 20, filters?: Record<string, any>): Observable<any> {
    return this.api.get<any>('/agents/list', { page, page_size: pageSize, ...filters });
  }

  getTopPerformers(filters?: Record<string, any>): Observable<any[]> {
    return this.api.get<any[]>('/agents/top-performers', filters);
  }

  getNeedsAttention(filters?: Record<string, any>): Observable<any[]> {
    return this.api.get<any[]>('/agents/needs-attention', filters);
  }

  getDetail(agentName: string, filters?: Record<string, any>): Observable<any> {
    return this.api.get<any>(`/agents/detail/${encodeURIComponent(agentName)}`, filters);
  }

  getInsights(agentName: string): Observable<any> {
    return this.api.get<any>(`/insights/agent/${encodeURIComponent(agentName)}/latest`);
  }
}
