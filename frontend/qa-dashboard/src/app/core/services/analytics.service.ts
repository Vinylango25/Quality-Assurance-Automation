import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';
import { AnalyticsSummary, ScoreTrend, AgentPerformance, HeatmapData, WordCloudItem } from '../models/analytics.model';

@Injectable({ providedIn: 'root' })
export class AnalyticsService {
  constructor(private api: ApiService) {}

  getSummary(filters?: Record<string, any>): Observable<AnalyticsSummary> {
    return this.api.get<AnalyticsSummary>('/analytics/summary', filters);
  }

  getScoreTrend(filters?: Record<string, any>): Observable<ScoreTrend[]> {
    return this.api.get<ScoreTrend[]>('/analytics/scores/trend', filters);
  }

  getAgentPerformance(filters?: Record<string, any>): Observable<AgentPerformance[]> {
    return this.api.get<AgentPerformance[]>('/analytics/agents', filters);
  }

  getHeatmap(filters?: Record<string, any>): Observable<HeatmapData> {
    return this.api.get<HeatmapData>('/analytics/heatmap', filters);
  }

  getWordCloud(filters?: Record<string, any>): Observable<WordCloudItem[]> {
    return this.api.get<WordCloudItem[]>('/analytics/word-cloud', filters);
  }

  getTeams(filters?: Record<string, any>): Observable<any[]> {
    return this.api.get<any[]>('/analytics/teams', filters);
  }
}
