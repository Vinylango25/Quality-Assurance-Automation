import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { ApiService } from './api.service';

@Injectable({ providedIn: 'root' })
export class CampaignsService {
  constructor(private api: ApiService) {}

  getAverages(filters?: Record<string, any>): Observable<any[]> {
    return this.api.get<any[]>('/campaigns/averages', filters);
  }

  getList(): Observable<string[]> {
    return this.api.get<string[]>('/campaigns/list');
  }

  getRankings(filters?: Record<string, any>): Observable<any[]> {
    return this.api.get<any[]>('/campaigns/rankings', filters);
  }

  getTrends(filters?: Record<string, any>): Observable<any> {
    return this.api.get<any>('/campaigns/trends', filters);
  }

  getDistribution(filters?: Record<string, any>): Observable<any[]> {
    return this.api.get<any[]>('/campaigns/distribution', filters);
  }
}
