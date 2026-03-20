import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { CardModule } from 'primeng/card';
import { TableModule } from 'primeng/table';
import { ButtonModule } from 'primeng/button';
import { RippleModule } from 'primeng/ripple';
import { ProgressSpinnerModule } from 'primeng/progressspinner';
import { TooltipModule } from 'primeng/tooltip';
import { TagModule } from 'primeng/tag';
import { ValuationService } from '../../core/services/valuation.service';
import { ValuationListItem } from '../../core/models/valuation.model';

@Component({
  selector: 'app-history',
  templateUrl: './history.component.html',
  styleUrls: ['./history.component.scss'],
  standalone: true,
  imports: [
    CommonModule,
    RouterLink,
    CardModule,
    TableModule,
    ButtonModule,
    RippleModule,
    ProgressSpinnerModule,
    TooltipModule,
    TagModule,
  ],
})
export class HistoryComponent implements OnInit {
  rows: ValuationListItem[] = [];
  loading = true;
  error: string | null = null;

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

  verdictSeverity(verdict: string): 'success' | 'danger' | 'warning' {
    switch (verdict) {
      case 'UNDERVALUED': return 'success';
      case 'OVERVALUED':  return 'danger';
      default:            return 'warning';
    }
  }
}
