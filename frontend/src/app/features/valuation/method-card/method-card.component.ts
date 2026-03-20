import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CardModule } from 'primeng/card';
import { DividerModule } from 'primeng/divider';
import { MetricTableComponent } from '../../../shared/metric-table/metric-table.component';
import { MethodResult } from '../../../core/models/valuation.model';

@Component({
  selector: 'app-method-card',
  templateUrl: './method-card.component.html',
  styleUrls: ['./method-card.component.scss'],
  standalone: true,
  imports: [CommonModule, CardModule, DividerModule, MetricTableComponent],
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

  get upsideIcon(): string {
    return (this.result?.upside ?? 0) >= 0 ? 'pi pi-arrow-up' : 'pi pi-arrow-down';
  }
}
