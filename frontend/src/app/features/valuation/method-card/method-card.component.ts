import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatDividerModule } from '@angular/material/divider';
import { MetricTableComponent } from '../../../shared/metric-table/metric-table.component';
import { MethodResult } from '../../../core/models/valuation.model';

@Component({
  selector: 'app-method-card',
  templateUrl: './method-card.component.html',
  styleUrls: ['./method-card.component.scss'],
  standalone: true,
  imports: [CommonModule, MatCardModule, MatIconModule, MatDividerModule, MetricTableComponent],
})
export class MethodCardComponent {
  @Input() label = '';
  @Input() result!: MethodResult;
  @Input() currentPrice = 0;

  get upsideClass(): string {
    const u = this.result?.upside;
    if (u == null) return '';
    return u >= 0 ? 'upside-positive' : 'upside-negative';
  }

  get upsideSign(): string {
    const u = this.result?.upside;
    if (u == null) return '';
    return u >= 0 ? '+' : '';
  }
}
