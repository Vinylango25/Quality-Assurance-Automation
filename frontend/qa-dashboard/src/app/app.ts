import { Component, signal } from '@angular/core';
import { NavigationEnd, Router, RouterOutlet } from '@angular/router';
import { CommonModule } from '@angular/common';
import { filter } from 'rxjs';
import { Header } from './layouts/header/header';
import { Sidebar } from './layouts/sidebar/sidebar';
import { Footer } from './layouts/footer/footer';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, RouterOutlet, Header, Sidebar, Footer],
  templateUrl: './app.html',
  styleUrls: ['./app.css'],
})
export class App {
  isCollapsed = false;
  isMobileMenuOpen = false;
  showLayout = true;
  protected readonly title = signal('Quality Assurance Project');

  constructor(private router: Router) {
    this.router.events
      .pipe(filter((event: any) => event instanceof NavigationEnd))
      .subscribe((event: any) => {
        this.showLayout = !event.url.includes('/login');
      });
  }

  onSidebarToggle(collapsed: boolean): void { this.isCollapsed = collapsed; }
  onMobileMenuToggle(isOpen: boolean): void { this.isMobileMenuOpen = isOpen; }
  closeMobileMenu(): void { this.isMobileMenuOpen = false; }
}
