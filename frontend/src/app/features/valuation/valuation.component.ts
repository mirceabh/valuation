import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { ButtonModule } from 'primeng/button';
import { RippleModule } from 'primeng/ripple';
import { ProgressSpinnerModule } from 'primeng/progressspinner';
import { DividerModule } from 'primeng/divider';
import { TooltipModule } from 'primeng/tooltip';
import { CompositeScoreComponent } from '../../shared/composite-score/composite-score.component';
import { MethodCardComponent } from './method-card/method-card.component';
import { ValuationService } from '../../core/services/valuation.service';
import { ValuationResponse, METHOD_LABELS } from '../../core/models/valuation.model';

@Component({
  selector: 'app-valuation',
  templateUrl: './valuation.component.html',
  styleUrls: ['./valuation.component.scss'],
  standalone: true,
  imports: [
    CommonModule,
    ButtonModule,
    RippleModule,
    ProgressSpinnerModule,
    DividerModule,
    TooltipModule,
    CompositeScoreComponent,
    MethodCardComponent,
  ],
})
export class ValuationComponent implements OnInit {
  ticker = '';
  result: ValuationResponse | null = null;
  loading = true;
  error: string | null = null;
  methodLabels = METHOD_LABELS;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private valuationService: ValuationService,
  ) {}

  ngOnInit(): void {
    this.ticker = this.route.snapshot.paramMap.get('ticker')!.toUpperCase();
    this.load();
  }

  load(): void {
    this.loading = true;
    this.error = null;
    this.valuationService.getValuation(this.ticker).subscribe({
      next: r => { this.result = r; this.loading = false; },
      error: () => this.runFresh(),
    });
  }

  runFresh(): void {
    this.valuationService.runValuation(this.ticker).subscribe({
      next: r => { this.result = r; this.loading = false; },
      error: (err: Error) => { this.error = err.message; this.loading = false; },
    });
  }

  refresh(): void {
    this.loading = true;
    this.result = null;
    this.runFresh();
  }

  get methodEntries() {
    if (!this.result) return [];
    return Object.entries(this.result.methods)
      .filter(([, v]) => v !== null)
      .map(([key, value]) => ({
        key,
        label: this.methodLabels[key] ?? key,
        result: value!,
      }));
  }

  verdictClass(): string {
    switch (this.result?.verdict) {
      case 'UNDERVALUED':  return 'verdict-undervalued';
      case 'OVERVALUED':   return 'verdict-overvalued';
      default:             return 'verdict-fairly';
    }
  }

  verdictIcon(): string {
    switch (this.result?.verdict) {
      case 'UNDERVALUED':  return 'pi pi-arrow-up';
      case 'OVERVALUED':   return 'pi pi-arrow-down';
      default:             return 'pi pi-minus';
    }
  }

  back(): void {
    this.router.navigate(['/']);
  }
}
