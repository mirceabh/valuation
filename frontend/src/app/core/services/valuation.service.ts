import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { ValuationResponse, ValuationListItem } from '../models/valuation.model';
import { CompanyInfo } from '../models/company.model';

@Injectable({ providedIn: 'root' })
export class ValuationService {
  constructor(private http: HttpClient) {}

  /** Run a fresh valuation (POST — always fetches live data) */
  runValuation(ticker: string): Observable<ValuationResponse> {
    return this.http.post<ValuationResponse>(`/api/valuation/${ticker}`, {});
  }

  /** Get the latest cached valuation for a ticker (GET) */
  getValuation(ticker: string): Observable<ValuationResponse> {
    return this.http.get<ValuationResponse>(`/api/valuation/${ticker}`);
  }

  /** List all past valuations */
  listValuations(skip = 0, limit = 50): Observable<ValuationListItem[]> {
    return this.http.get<ValuationListItem[]>(`/api/valuation?skip=${skip}&limit=${limit}`);
  }

  /** Get company profile without running valuation */
  getCompanyInfo(ticker: string): Observable<CompanyInfo> {
    return this.http.get<CompanyInfo>(`/api/company/${ticker}`);
  }
}
