import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormControl, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { CardModule } from 'primeng/card';
import { InputTextModule } from 'primeng/inputtext';
import { ButtonModule } from 'primeng/button';
import { RippleModule } from 'primeng/ripple';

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
    RippleModule,
  ],
})
export class HomeComponent {
  tickerControl = new FormControl('', [
    Validators.required,
    Validators.pattern(/^[A-Za-z.\-]{1,10}$/),
  ]);
  popular = POPULAR;

  constructor(private router: Router) {}

  evaluate(): void {
    if (this.tickerControl.invalid) return;
    const ticker = this.tickerControl.value!.toUpperCase().trim();
    this.router.navigate(['/valuation', ticker]);
  }

  selectPopular(ticker: string): void {
    this.tickerControl.setValue(ticker);
    this.evaluate();
  }
}
