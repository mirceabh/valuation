export interface CompanyInfo {
  ticker: string;
  name: string;
  sector: string;
  industry: string;
  current_price: number;
  market_cap: number;
  beta: number;
  eps_ttm: number;
  pe_ratio: number | null;
  forward_pe: number | null;
  dividend_yield: number | null;
  shares_outstanding: number;
}
