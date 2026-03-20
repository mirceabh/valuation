import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormControl, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { CardModule } from 'primeng/card';
import { InputTextModule } from 'primeng/inputtext';
import { ButtonModule } from 'primeng/button';
import { ProgressSpinnerModule } from 'primeng/progressspinner';
import { RippleModule } from 'primeng/ripple';
import { ValuationService } from '../../core/services/valuation.service';

const POPULAR = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA', 'BRK-B', 'JPM', 'JNJ'];

@Component({
  selector: 'app-home',
  templateUrl: './home.component.html',
  styleUrls: ['./home.component.scss'],
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    CardModule,
    InputTextModule,
    ButtonModule,
    ProgressSpinnerModule,
    RippleModule,
  ],
})
export class HomeComponent {
  tickerControl = new FormControl('', [
    Validators.required,
    Validators.pattern(/^[A-Za-z.\-]{1,10}$/),
  ]);
  loading = false;
  error: string | null = null;
  popular = POPULAR;

  constructor(private router: Router, private valuationService: ValuationService) {}

  evaluate(): void {
    if (this.tickerControl.invalid) return;
    const ticker = this.tickerControl.value!.toUpperCase().trim();
    this.loading = true;
    this.error = null;

    this.valuationService.runValuation(ticker).subscribe({
      next: () => this.router.navigate(['/valuation', ticker]),
      error: (err: Error) => {
        this.error = err.message;
        this.loading = false;
      },
    });
  }

  selectPopular(ticker: string): void {
    this.tickerControl.setValue(ticker);
    this.evaluate();
  }
}
