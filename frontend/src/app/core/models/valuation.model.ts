export interface MethodResult {
  fair_value: number | null;
  upside: number | null;       // % vs current price
  details: Record<string, unknown> | null;
}

export interface CompositeResult {
  low: number;
  base: number;
  high: number;
  margin_of_safety_price: number;
}

export type Verdict = 'UNDERVALUED' | 'FAIRLY VALUED' | 'OVERVALUED';

export interface ValuationResponse {
  id: number | null;
  ticker: string;
  company_name: string;
  sector: string | null;
  current_price: number;
  currency: string;
  methods: Record<string, MethodResult | null>;
  composite: CompositeResult;
  verdict: Verdict;
  calculated_at: string;
}

export interface ValuationListItem {
  id: number;
  ticker: string;
  company_name: string;
  sector: string | null;
  current_price: number;
  verdict: Verdict;
  composite_base: number | null;
  calculated_at: string;
}

export const METHOD_LABELS: Record<string, string> = {
  dcf:         'Discounted Cash Flow (DCF)',
  pe_trailing: 'P/E Trailing',
  pe_forward:  'P/E Forward',
  peg:         'PEG (Peter Lynch)',
  ev_ebitda:   'EV/EBITDA',
  pb:          'Price-to-Book',
  ddm:         'Dividend Discount (DDM)',
  graham:      'Benjamin Graham',
  ps:          'Price-to-Sales',
};
