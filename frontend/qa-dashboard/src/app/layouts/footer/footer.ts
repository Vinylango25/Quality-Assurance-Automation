import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-footer',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="text-center text-xs text-gray-400 dark:text-gray-600 py-2">
      Quality Assurance Project &copy; {{ year }} — Portfolio Demo
    </div>
  `,
})
export class Footer {
  year = new Date().getFullYear();
}
