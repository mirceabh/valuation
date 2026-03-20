import { Component, Input, OnChanges } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatDividerModule } from '@angular/material/divider';
import { CompositeResult } from '../../core/models/valuation.model';

@Component({
  selector: 'app-composite-score',
  templateUrl: './composite-score.component.html',
  styleUrls: ['./composite-score.component.scss'],
  standalone: true,
  imports: [CommonModule, MatCardModule, MatIconModule, MatDividerModule],
})
export class CompositeScoreComponent implements OnChanges {
  @Input() composite!: CompositeResult;
  @Input() currentPrice = 0;

  pricePosition = 50;

  ngOnChanges(): void {
    const { low, high } = this.composite;
    const range = high - low;
    if (range > 0) {
      this.pricePosition = Math.min(100, Math.max(0,
        ((this.currentPrice - low) / range) * 100,
      ));
    }
  }

  get upsideToBase(): string {
    const pct = ((this.composite.base - this.currentPrice) / this.currentPrice) * 100;
    return (pct >= 0 ? '+' : '') + pct.toFixed(1) + '%';
  }

  get upsideClass(): string {
    const pct = this.composite.base - this.currentPrice;
    return pct >= 0 ? 'upside-positive' : 'upside-negative';
  }
}
