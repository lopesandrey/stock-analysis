# System Innovations - Roadmap and Status

Control document for implemented and pending innovations.
Last updated: 2026-03-19

---

## Plan Architecture (Monetization)

The system uses **feature flags** (`backend/core/features.py`) to control access by plan:

| Plan | Price | Features |
|------|-------|----------|
| FREE | Free | Basic technical analysis, indicators, candle patterns, score 0-100 |
| PRO | - | + Advanced scoring, confluence, composite score, macro, historical patterns, fundamental, institutional flow |
| PREMIUM | - | + AI (Claude), multi-timeframe, AI memory, alerts |

**Endpoint**: `GET /api/features` returns the user's features.
**Guard**: Premium endpoints return `403 { code: "FEATURE_LOCKED" }` when blocked.
**Default**: PREMIUM for everyone during development.

**TODO**: Integrate with the users table in the database (`plan` field in auth.db).

---

## Implemented Phases

### Phase 1 - Performance Dashboard
**Status**: Done | **Commit**: `bbf552b` | **Plan**: PRO

**Backend**:
- `analysis/backtesting.py` → `get_dashboard_stats()` with complete metrics
- `GET /api/backtesting/dashboard` - stats for the dashboard

**Frontend**:
- `/dashboard` - new page with 6 visualizations (recharts)
- `DashboardCharts/` - 6 components: OverviewCards, RecDistributionChart, ScoreDistributionChart, TickerTable, RegimeChart, TimelineTable
- "Dashboard" button in AppHeader

**Data displayed**: total recommendations, 5d/20d accuracy, average return, distribution by recommendation, score distribution, best/worst tickers, performance by regime, timeline.

---

### Phase 2 - Macro and Sector Context
**Status**: Done | **Commit**: `bbf552b` | **Plan**: PRO

**Backend**:
- `services/macro_service.py` - fetches IBOV (^BVSP) and USD/BRL via yfinance
  - 1-hour cache
  - Computes regime (BULLISH/BEARISH/RANGING), RSI, 1d/5d/20d change
  - `get_sector_macro_impact()` - sector impact (-10 to +10)
- `GET /api/macro` - standalone macro data
- Integrated into the `analyze_stock()` pipeline as a score modifier

**Frontend**:
- `MacroPanel/` - sidebar panel with IBOV, USD/BRL, sector impact
- 4 files: types, constants, helpers, component

**Sector logic**:
- Commodities: benefit from a strong dollar
- Financials: correlated with IBOV
- Consumer: benefits from a weak dollar
- Utilities: defensive
- Technology: sensitive to risk appetite

---

### Phase 3 - Multi-Timeframe Confluence
**Status**: Done | **Commit**: `1b0fdee` | **Plan**: PREMIUM

**Backend**:
- `analysis/multi_timeframe.py` - crosses signals from 15m, 1h and 1d
- `GET /api/stock/<symbol>/multi-timeframe` - analyzes all 3 timeframes
- Alignment scoring: +8 (3 aligned), +3 (2 aligned), -5 (divergent)

**Frontend**:
- `MultiTimeframePanel/` - panel with details per timeframe
- Shows score, recommendation and RSI for each timeframe
- 4 files: types, constants, helpers, component

**Note**: This endpoint is heavier (3 full analyses). Separate call via the `useMultiTimeframe` hook.

---

### Phase 4 - AI with Memory and Feedback Loop
**Status**: Done | **Commit**: `21fc520` | **Plan**: PREMIUM

**Backend**:
- `analysis/ai_memory.py` - generates historical performance context
- Section 13 of the Claude prompt with:
  - Recent system accuracy (last 50 evaluated)
  - History of the specific ticker (last 5 analyses)
  - Performance in the current regime
  - Alerts when the regime has a negative historical return
- `include_memory=True` parameter in `generate_comprehensive_ai_prompt()`

**Impact**: The AI now knows when the system was wrong in similar situations and adjusts its confidence.

---

### Phase 5 - Pattern Recognition with History
**Status**: Done | **Commit**: `b3a9745` | **Plan**: PRO

**Backend**:
- `analysis/pattern_history.py` - detects patterns in backtesting
- 5 pattern types detected:
  1. `SCORE_RANGE` - win rate in the same score range
  2. `REGIME` - performance of buys in the current regime
  3. `REGIME_STRUCTURE` - regime + market structure combo
  4. `CONFLUENCE` - performance with similar confluence
  5. `TICKER` - specific ticker history
- Confidence adjustment (-10 to +10) applied to the score

**Frontend**:
- `PatternsPanel/` - panel with win rate per detected pattern
- Highlights "strong pattern" when win rate > 70%

---

### Phase 6 - Feature Flags (Plan System)
**Status**: Done | **Commit**: `cdc2fc3`

**Backend**:
- `core/features.py` - feature flag system
- `Feature` class with all named features
- `PLAN_FEATURES` maps plan -> set of features
- `get_user_features(user_id)` returns the user's features
- `feature_available(feature, user_id)` quick check
- Guards in `analyze_stock()` for macro and pattern_history
- Guards on the `ai-analysis` and `multi-timeframe` endpoints
- `GET /api/features` returns the user's features

**TODO**:
- [ ] Integrate with the database (users.plan table)
- [ ] Frontend: hide/show components based on features
- [ ] Frontend: show upgrade prompt when a feature is blocked

---

### Phase 7 - Intelligent Risk Management
**Status**: Done | **Commit**: `d0236a7` | **Plan**: PRO

**Backend**:
- `analysis/risk_management.py` - intelligent position sizing
- `POST /api/stock/<symbol>/position-sizing` - receives capital, returns sizing
- Calculates:
  - Number of shares based on the maximum risk (% of capital)
  - Risk adjustment by confidence score
  - Simplified Kelly Criterion (Half Kelly, more conservative)
  - Automatic reduction in high volatility
  - Gain/loss scenarios
  - Size label (POSICAO_GRANDE/MEDIA/PEQUENA/MINIMA, i.e. LARGE/MEDIUM/SMALL/MINIMUM position)

**TODO**:
- [ ] Frontend: PositionSizingPanel component with capital input
- [ ] Frontend: integrate into the analysis page

---

### Phase 8 - Institutional Flow (Smart Money)
**Status**: Done | **Commit**: `7f38828` | **Plan**: PRO

**Backend**:
- `analysis/institutional_flow.py` - detects institutional movements
- 4 independent analyses:
  1. Volume Spikes (2x+ the 20d average)
  2. Advanced A/D Line with divergences
  3. Smart Money Score (-100 to +100)
  4. Institutional blocks (volume 3x + body 2x)
- Consolidated score (-10 to +10) with direction and strength
- Integrated into the pipeline behind a feature flag

**Frontend**:
- `InstitutionalFlowPanel/` - panel with all flow indicators
- Shows: flow score, smart money, A/D line, spikes, blocks

---

## Pending Phases

### Phase 9 - Smart Alerts
**Status**: Pending | **Plan**: PREMIUM

**Goal**: Notify the user when specific conditions occur.

**Requirements**:
- [ ] `alerts` table in the database (ticker, condition, active)
- [ ] Scheduled job that checks conditions periodically
- [ ] Alert types: score above X, divergence detected, volume spike, regime change
- [ ] Delivery system: email, webhook, or push notification
- [ ] Frontend: alert management page
- [ ] Frontend: history of triggered alerts

**Dependencies**: Scheduling infrastructure (cron/celery), email or push service.

---

### Phase 10 - News Sentiment
**Status**: Pending | **Plan**: PREMIUM

**Goal**: Analyze sentiment of news about stocks and the market.

**Requirements**:
- [ ] Integrate a news API (Google News, NewsAPI, or scraping of Brazilian sites)
- [ ] Use Claude to classify sentiment (POSITIVO/NEGATIVO/NEUTRO, i.e. POSITIVE/NEGATIVE/NEUTRAL)
- [ ] Compute sentiment score per ticker
- [ ] Integrate as a modifier in the scoring pipeline
- [ ] Frontend: panel of recent news with sentiment
- [ ] News cache (avoid excessive requests)

**Dependencies**: News API (paid or scraping), Claude call costs.

---

### Phase 11 - ML Scoring (Long Term)
**Status**: Planned | **Plan**: PREMIUM

**Goal**: Machine learning model trained on backtesting history.

**Requirements**:
- [ ] Accumulate 500+ evaluated recommendations in backtesting.db
- [ ] Feature engineering: extract features from indicators + regime + structure
- [ ] Train a model (Random Forest or XGBoost) to predict 5d/20d return
- [ ] Validation with walk-forward (do not use future data)
- [ ] Serve the model via an endpoint with success probability
- [ ] Retrain periodically with new data
- [ ] Frontend: show ML probability next to the technical score

**Dependencies**: Sufficient data volume, scikit-learn or xgboost.

---

## General Pending Items (Infrastructure)

### Backend
- [ ] Scheduled job to check backtesting results (update_recommendation_results)
- [ ] Scheduled job to periodically recalculate accuracy_stats
- [ ] Integrate the real `user_id` in feature flags (today it is PREMIUM for everyone)
- [ ] Rate limiting per plan
- [ ] Structured logging for monitoring

### Frontend
- [ ] Upgrade prompt component (when a feature is blocked)
- [ ] Plans/pricing page
- [ ] PositionSizingPanel (risk management frontend)
- [ ] Mobile responsiveness of the new panels
- [ ] Loading states for MultiTimeframe (it is heavier)

### Monetization
- [ ] Define plan prices
- [ ] Integrate a payment gateway (Stripe, Mercado Pago)
- [ ] Subscriptions table in the database
- [ ] Expiration/renewal logic
- [ ] Trial period for PREMIUM

---

## Files Created/Modified per Phase

```
Phase 1-2: Dashboard + Macro
  NEW  backend/services/macro_service.py
  NEW  frontend/src/app/dashboard/page.tsx (+types, +constants)
  NEW  frontend/src/components/DashboardCharts/ (6 components)
  NEW  frontend/src/components/MacroPanel/ (4 files)
  MOD  backend/analysis/backtesting.py (get_dashboard_stats)
  MOD  backend/api.py (3 endpoints, macro in the pipeline)

Phase 3: Multi-Timeframe
  NEW  backend/analysis/multi_timeframe.py
  NEW  frontend/src/components/MultiTimeframePanel/ (5 files)
  NEW  frontend/src/hooks/services/useMultiTimeframe.ts
  MOD  backend/api.py (multi-timeframe endpoint)

Phase 4: AI Memory
  NEW  backend/analysis/ai_memory.py
  MOD  backend/services/ai_service.py (section 13, include_memory)

Phase 5: Pattern History
  NEW  backend/analysis/pattern_history.py
  NEW  frontend/src/components/PatternsPanel/ (5 files)
  MOD  backend/api.py (pattern in the pipeline)

Phase 6: Feature Flags
  NEW  backend/core/features.py
  MOD  backend/api.py (guards, /api/features endpoint)

Phase 7: Risk Management
  NEW  backend/analysis/risk_management.py
  MOD  backend/api.py (position-sizing endpoint)

Phase 8: Institutional Flow
  NEW  backend/analysis/institutional_flow.py
  NEW  frontend/src/components/InstitutionalFlowPanel/ (3 files)
  MOD  backend/api.py (flow in the pipeline)
```
