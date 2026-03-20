import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./features/home/home.component').then(m => m.HomeComponent),
  },
  {
    path: 'valuation/:ticker',
    loadComponent: () =>
      import('./features/valuation/valuation.component').then(m => m.ValuationComponent),
  },
  {
    path: 'history',
    loadComponent: () =>
      import('./features/history/history.component').then(m => m.HistoryComponent),
  },
  { path: '**', redirectTo: '' },
];
