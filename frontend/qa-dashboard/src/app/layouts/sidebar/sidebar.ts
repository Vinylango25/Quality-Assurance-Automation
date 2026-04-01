import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { MatListModule } from '@angular/material/list';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive, MatListModule, MatIconModule, MatButtonModule],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.css',
})
export class Sidebar {
  @Output() collapsedChange = new EventEmitter<boolean>();
  @Output() closeMenu = new EventEmitter<void>();
  @Input() isMobile = false;
  @Input() isOpen = false;

  isCollapsed = false;

  menuItems = [
    { label: 'Dashboard',          icon: 'dashboard',       route: '/dashboard' },
    { label: 'Campaigns',          icon: 'campaign',        route: '/campaigns' },
    { label: 'Agents',             icon: 'people',          route: '/agents' },
    { label: 'Score Cards',        icon: 'assignment',      route: '/score-cards' },
    { label: 'Ticket Evaluations', icon: 'fact_check',      route: '/ticket-evaluations' },
  ];

  toggleSidebar(): void {
    this.isCollapsed = !this.isCollapsed;
    this.collapsedChange.emit(this.isCollapsed);
  }

  onMenuItemClick(): void {
    if (this.isMobile) { this.closeMenu.emit(); }
  }
}
