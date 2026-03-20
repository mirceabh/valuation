import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatTableModule } from '@angular/material/table';
import { MatSortModule } from '@angular/material/sort';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';
import { MatTooltipModule } from '@angular/material/tooltip';
import { ValuationService } from '../../core/services/valuation.service';
import { ValuationListItem } from '../../core/models/valuation.model';

@Component({
  selector: 'app-history',
  templateUrl: './history.component.html',
  styleUrls: ['./history.component.scss'],
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatTableModule,
    MatSortModule,
    MatProgressSpinnerModule,
    MatButtonModule,
    MatIconModule,
    MatChipsModule,
    MatTooltipModule,
  ],
})
export class HistoryComponent implements OnInit {
  rows: ValuationListItem[] = [];
  loading = true;
  error: string | null = null;

  displayedColumns = ['ticker', 'company_name', 'sector', 'current_price', 'composite_base', 'verdict', 'calculated_at', 'actions'];

  constructor(private valuationService: ValuationService, private router: Router) {}

  ngOnInit(): void {
    this.valuationService.listValuations().subscribe({
      next: data => { this.rows = data; this.loading = false; },
      error: (err: Error) => { this.error = err.message; this.loading = false; },
    });
  }

  open(ticker: string): void {
    this.router.navigate(['/valuation', ticker]);
  }

  verdictClass(verdict: string): string {
    switch (verdict) {
      case 'UNDERVALUED': return 'verdict-undervalued';
      case 'OVERVALUED':  return 'verdict-overvalued';
      default:            return 'verdict-fairly';
    }
  }
}
