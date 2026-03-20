# Valuation Methods

The application computes fair value using up to 9 independent methods. Methods that lack the required data for a given company are skipped. The composite score aggregates only the valid results.

---

## 1. Discounted Cash Flow (DCF)

**File:** `backend/models/dcf.py`

Projects future free cash flows and discounts them to present value using WACC.

```
FCF growth rate  = historical average (last 3–5 years)
Projection       = 10 years of FCF, then terminal value
Terminal value   = FCF_10 * (1 + 2.5%) / (WACC - 2.5%)
Intrinsic value  = Σ [FCF_t / (1 + WACC)^t] + Terminal Value
Price per share  = (Intrinsic value - Net Debt) / Shares outstanding
```

**Applicable when:** FCF is positive.

---

## 2. P/E Relative Valuation

**File:** `backend/models/pe_valuation.py`

Compares EPS to the sector median P/E ratio. Two variants:

- **Trailing P/E:** `Fair value = EPS_TTM × Sector median P/E`
- **Forward P/E:** `Fair value = EPS_Forward × Sector median P/E`

**Applicable when:** EPS > 0.

---

## 3. PEG Ratio (Peter Lynch)

**File:** `backend/models/pe_valuation.py`

P/E adjusted for earnings growth. PEG = 1 implies fair value.

```
Fair value P/E = EPS growth rate (%)
Fair value     = Fair value P/E × EPS × 15
```

**Applicable when:** EPS > 0 and growth rate available.

---

## 4. EV/EBITDA

**File:** `backend/models/ev_ebitda.py`

Enterprise value relative to EBITDA. Useful for capital-intensive companies.

```
Enterprise value = EBITDA × Sector median EV/EBITDA multiple
Fair value/share = (Enterprise value - Net Debt) / Shares outstanding
```

**Applicable when:** EBITDA > 0.

---

## 5. Price-to-Book (P/B)

**File:** `backend/models/pb_valuation.py`

Best for banks and companies with large tangible assets.

```
Fair value = Book value per share × Sector median P/B multiple
BVPS       = (Total Assets - Total Liabilities) / Shares outstanding
```

**Applicable when:** Book value per share > 0.

---

## 6. Dividend Discount Model (DDM)

**File:** `backend/models/ddm.py`

Gordon Growth Model for mature, dividend-paying companies.

```
Fair value = D1 / (ke - g)

  D1 = next year's expected dividend = D0 × (1 + g)
  ke = cost of equity (WACC)
  g  = historical dividend growth rate
```

**Applicable when:** Dividends are paid and payout ratio > 20%.

---

## 7. Benjamin Graham Formula

**File:** `backend/models/graham.py`

Two conservative estimates:

**Graham Number** (absolute floor):
```
Graham Number = sqrt(22.5 × EPS × Book value per share)
```

**Graham Formula** (growth-adjusted):
```
Intrinsic value = EPS × (8.5 + 2g) × 4.4 / AAA_bond_yield

  g   = expected EPS growth rate (next 7–10 years)
  4.4 = average AAA bond yield in Graham's era (used as normalizer)
```

**Applicable when:** EPS > 0 and book value > 0.

---

## 8. Price-to-Sales (P/S)

**File:** `backend/models/ps_valuation.py`

Useful for growth companies with negative earnings.

```
Fair value = Revenue per share × Sector median P/S multiple
```

**Applicable when:** Revenue > 0.

---

## Composite Score

**File:** `backend/services/composite.py`

All valid fair values are aggregated into a range:

| Output | Calculation |
|--------|-------------|
| `low` | 20th percentile of all valid fair values |
| `base` | Median of all valid fair values |
| `high` | 80th percentile of all valid fair values |
| `margin_of_safety_price` | `base × 0.75` |

**Verdict thresholds:**

| Verdict | Condition |
|---------|-----------|
| `UNDERVALUED` | Current price < `base × 0.85` |
| `FAIRLY VALUED` | `base × 0.85` ≤ Current price ≤ `base × 1.15` |
| `OVERVALUED` | Current price > `base × 1.15` |

---

## WACC

**File:** `backend/services/wacc.py`

```
WACC = (E/V) × Re + (D/V) × Rd × (1 - Tax rate)

Cost of equity (CAPM):
  Re = Rf + β × ERP
  Rf  = 4.5%  (risk-free rate)
  ERP = 5.5%  (equity risk premium)

Cost of debt:
  Rd = Rf + 1.5% spread, tax-adjusted (tax rate = 21%)

WACC is clamped between 5% and 20%.
```

---

## Limitations

- **DCF** is highly sensitive to small changes in WACC or growth rate.
- **P/B** is not meaningful for asset-light businesses (software, SaaS).
- **DDM** cannot be applied to non-dividend-paying companies.
- **Graham Formula** is a quick screen, not a precise valuation.
- All sector multiples are static defaults — not live market data.
- All outputs are estimates for **research and educational purposes only — not financial advice**.
