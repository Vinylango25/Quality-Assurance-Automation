import { Routes } from '@angular/router';
import { Login } from './features/login/login';
import { Dashboard } from './features/dashboard/dashboard';
import { Agents } from './features/agents/agents';
import { Campaigns } from './features/campaigns/campaigns';
import { TicketEvaluations } from './features/ticket-evaluations/ticket-evaluations';
import { ScorecardData } from './features/scorecard-data/scorecard-data';

export const routes: Routes = [
  { path: '', redirectTo: 'login', pathMatch: 'full' },
  { path: 'login', component: Login },
  { path: 'dashboard', component: Dashboard },
  { path: 'agents', component: Agents },
  { path: 'campaigns', component: Campaigns },
  { path: 'ticket-evaluations', component: TicketEvaluations },
  { path: 'score-cards', component: ScorecardData },
];
