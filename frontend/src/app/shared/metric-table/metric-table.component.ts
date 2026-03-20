import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-metric-table',
  templateUrl: './metric-table.component.html',
  styleUrls: ['./metric-table.component.scss'],
  standalone: true,
  imports: [CommonModule],
})
export class MetricTableComponent {
  @Input() data: Record<string, unknown> | null = null;

  get entries(): { key: string; value: string }[] {
    if (!this.data) return [];
    return Object.entries(this.data).map(([key, value]) => ({
      key: key.replace(/_/g, ' '),
      value: this.formatValue(value),
    }));
  }

  private formatValue(value: unknown): string {
    if (value == null) return '—';
    if (typeof value === 'number') {
      return Number.isInteger(value)
        ? value.toLocaleString()
        : value.toLocaleString(undefined, { maximumFractionDigits: 4 });
    }
    return String(value);
  }
}
