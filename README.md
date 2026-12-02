# B3 Stock Analysis

AI-powered technical analysis system for Brazilian stocks (B3 - Bolsa de Valores do Brasil) with multi-layered scoring, smart money concepts, and automated opportunity scanning.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Node.js](https://img.shields.io/badge/node.js-18+-green.svg)
![Next.js](https://img.shields.io/badge/next.js-16-black.svg)
![pnpm](https://img.shields.io/badge/pnpm-10+-orange.svg)
![Flask](https://img.shields.io/badge/flask-python-lightgrey.svg)
![SQLite](https://img.shields.io/badge/database-SQLite-blue.svg)
![Claude AI](https://img.shields.io/badge/AI-Claude-blueviolet.svg)

> **Disclaimer:** this is an educational/portfolio project. Nothing it produces is financial advice, and past backtest results do not predict future returns.

## Features

The analysis text and the user interface are in Brazilian Portuguese by design, since the target market is Brazil.

### Analysis Engine

- **4-Layer Scoring System** - Base, advanced, composite, and fundamental scoring modules
- **Candlestick Pattern Recognition** - Automatic detection of chart patterns
- **Technical Signals & Confluence** - Signal generation with multi-indicator confluence analysis
- **Smart Money Concepts** - Fair value gaps, liquidity zones, institutional flow detection
- **Market Structure** - Break of structure (BOS) and change of character (CHOCH)
- **Wyckoff Analysis** - Phase detection for accumulation/distribution
- **Market Regime Detection** - Trending, ranging, and volatile market classification
- **Multi-Timeframe Analysis** - 15m, 1h, and 1d timeframe correlation
- **Divergence Detection** - Price-indicator divergence identification
- **Volume Profile** - Volume distribution analysis
- **Entry Strategy & Risk Management** - Trade setup generation with position sizing
- **Verdict System** - Final verdict with title, conviction level, and alignment score (with history tracking)
- **Trade Summary** - Actionable trade suggestions with historical context

### AI-Powered Insights

- **Claude AI Integration** - Deep analysis using a comprehensive prompt with 13 data sections
- **Plain Language Reasoning** - Human-readable analysis backed by concrete data
- **Trade Setup Generation** - Entry points, targets, stop-loss, and risk-reward ratio
- **Category Deep-Dive** - In-depth analysis across 6 sub-sections
- **AI Memory** - Historical context injected into prompts for continuity

### Opportunity Scanner

- **Automated IBOV Scanning** - Continuous scan of IBOV stocks
- **8 Opportunity Types** - Multiple detection strategies
- **Adaptive Scheduler** - Interval adjusts based on market activity
- **Technical + AI Validation** - Opportunities validated by both engines
- **48h TTL** - Automatic expiration of stale opportunities

### Backtesting & Calibration

- **Automatic Recommendation Logging** - Every recommendation is recorded
- **Daily Verification** - Automated checks against real historical prices (yfinance)
- **Pattern History** - Score adjustment based on past pattern performance
- **Weekly Auto-Calibration** - Threshold self-tuning
- **Performance Dashboard** - Track accuracy and metrics over time

### Portfolio Simulator

- **Paper Trading** - Practice with multiple virtual portfolios
- **Trade Management** - Buy/sell operations with full CRUD
- **Real-Time P&L** - Live profit and loss calculation
- **Consolidated Positions** - Aggregated view across trades

### Authentication

- **JWT + Magic Link** - Passwordless authentication via email
- **Feature Flags** - Plan-based access control (FREE / PRO / PREMIUM)
- **Dev Login** - Simplified login for development

### User Interface

- **Professional Charts** - Candlestick charts with TradingView Lightweight Charts
- **Stock Ranking** - Top opportunities sorted by composite score
- **Backtesting Dashboard** - Performance metrics and accuracy tracking
- **Individual Analysis Page** - Full analysis view per ticker
- **Portfolio Management** - Simulator UI with positions and P&L
- **Dark Mode** - Modern, eye-friendly interface
- **36+ React Components** - Modular, type-safe UI

---

## Prerequisites

- **Node.js 18+**
- **pnpm 9+** (packageManager: pnpm@10.28.2)
- **Python 3.10+**
- **pip** (dependencies installed via `pip3 install -r requirements.txt`)

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/lopesandrey/stock-analysis.git
cd stock-analysis
```

### 2. Install Dependencies

```bash
# Install pnpm globally (if not installed)
npm install -g pnpm

# Install all dependencies (frontend + backend)
pnpm install:all
```

### 3. Configure Environment

Create `backend/.env` with your API keys:

```env
# Required - Claude AI analysis
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional - development mode
FLASK_DEBUG=1

# Optional - auto-generated if absent
JWT_SECRET=your_jwt_secret

# Optional - required for magic link emails
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your_email
SMTP_PASS=your_password
```

### 4. Start the Application

```bash
pnpm dev
```

### 5. Open in Browser

- **Frontend:** http://localhost:8888
- **Backend API:** http://localhost:9000

---

## Available Commands

### Development

| Command             | Description                                 |
| ------------------- | ------------------------------------------- |
| `pnpm dev`          | Start both frontend and backend in parallel |
| `pnpm dev:frontend` | Start only frontend (port 8888)             |
| `pnpm dev:backend`  | Start only backend (port 9000)              |

### Installation

| Command                 | Description                             |
| ----------------------- | --------------------------------------- |
| `pnpm install:all`      | Install frontend + backend dependencies |
| `pnpm install:frontend` | Install only frontend (Next.js)         |
| `pnpm install:backend`  | Install only backend (Python/Flask)     |

### Build & Production

| Command               | Description                      |
| --------------------- | -------------------------------- |
| `pnpm build`          | Build frontend for production    |
| `pnpm start`          | Start both in production mode    |
| `pnpm start:frontend` | Start frontend production server |
| `pnpm start:backend`  | Start backend with Gunicorn      |

### Testing & Quality

| Command             | Description                  |
| ------------------- | ---------------------------- |
| `pnpm lint`         | Run linter on frontend       |
| `pnpm typecheck`    | TypeScript type checking     |
| `pnpm test`         | Run all tests                |
| `pnpm test:backend` | Run Python tests with pytest |

### Cleanup

| Command               | Description                            |
| --------------------- | -------------------------------------- |
| `pnpm clean`          | Remove all generated files             |
| `pnpm clean:frontend` | Remove frontend node_modules and .next |
| `pnpm clean:backend`  | Remove backend cache files             |
| `pnpm clean:logs`     | Remove log files                       |

---

## API Reference

### Core Analysis

| Method | Endpoint                                 | Description                  |
| ------ | ---------------------------------------- | ---------------------------- |
| GET    | `/api/stocks-basic`                      | List stocks with pagination  |
| POST   | `/api/analyze-selected`                  | Batch technical analysis     |
| GET    | `/api/stock/<symbol>`                    | Full individual analysis     |
| GET    | `/api/stock/<symbol>/fundamental`        | Fundamental analysis         |
| GET    | `/api/stock/<symbol>/multi-timeframe`    | Multi-timeframe analysis     |

### AI Analysis

| Method | Endpoint                          | Description                    |
| ------ | --------------------------------- | ------------------------------ |
| GET    | `/api/ai-analysis/<symbol>`       | AI analysis for a stock        |
| POST   | `/api/ai-analysis-batch`          | Batch AI analysis (max 5)      |
| GET    | `/api/generate-prompt/<symbol>`   | Generate prompt for external AI|

### Scanner

| Method | Endpoint                       | Description                          |
| ------ | ------------------------------ | ------------------------------------ |
| GET    | `/api/scanner/opportunities`   | Active opportunities                 |
| POST   | `/api/scanner/trigger`         | Trigger manual scan                  |
| GET    | `/api/scanner/stats`           | Scanner statistics                   |
| GET    | `/api/scanner/performance`     | Performance (cross-ref backtesting)  |

### Backtesting

| Method | Endpoint                       | Description                          |
| ------ | ------------------------------ | ------------------------------------ |
| GET    | `/api/backtesting/dashboard`   | Performance dashboard                |
| GET    | `/api/backtesting/history`     | Recommendation history               |
| GET    | `/api/backtesting/accuracy`    | Accuracy statistics                  |
| POST   | `/api/backtesting/verify`      | Verify pending recommendations       |

### Simulator

| Method | Endpoint                                        | Description              |
| ------ | ------------------------------------------------ | ------------------------ |
| GET    | `/api/simulator/portfolios`                      | List portfolios          |
| POST   | `/api/simulator/portfolios`                      | Create portfolio         |
| GET    | `/api/simulator/portfolios/<id>`                 | Get portfolio            |
| PUT    | `/api/simulator/portfolios/<id>`                 | Update portfolio         |
| DELETE | `/api/simulator/portfolios/<id>`                 | Delete portfolio         |
| GET    | `/api/simulator/portfolios/<id>/trades`          | List trades              |
| POST   | `/api/simulator/portfolios/<id>/trades`          | Create trade             |
| DELETE | `/api/simulator/trades/<id>`                     | Delete trade             |
| GET    | `/api/simulator/portfolios/<id>/positions`       | Positions with P&L       |
| GET    | `/api/simulator/portfolios/<id>/summary`         | Consolidated summary     |
| GET    | `/api/simulator/portfolios/<id>/realized`        | Realized operations      |

### Authentication

| Method | Endpoint                      | Description            |
| ------ | ----------------------------- | ---------------------- |
| POST   | `/api/auth/register`          | Register new user      |
| POST   | `/api/auth/request-login`     | Request magic link     |
| POST   | `/api/auth/verify-token`      | Verify magic link token|
| GET    | `/api/auth/me`                | Get current user       |
| POST   | `/api/auth/logout`            | Logout                 |
| PUT    | `/api/auth/update-profile`    | Update user profile    |

---

## Project Structure

```
graph-analysis/
├── package.json                # Root monorepo config (pnpm workspaces + Turborepo)
├── pnpm-workspace.yaml         # pnpm workspace definition
├── turbo.json                  # Turborepo pipeline config
│
├── backend/                    # Python Flask API (port 9000)
│   ├── api.py                  # Main API - 47 endpoints
│   ├── requirements.txt        # Python dependencies
│   ├── analysis/               # 20+ analysis modules
│   │   ├── scoring.py          #   Base scoring
│   │   ├── advanced_scoring.py #   Advanced scoring
│   │   ├── composite_scoring.py#   Composite scoring
│   │   ├── fundamental_scoring.py # Fundamental scoring
│   │   ├── patterns.py         #   Candlestick patterns
│   │   ├── signals.py          #   Technical signals
│   │   ├── confluence.py       #   Signal confluence
│   │   ├── market_regime.py    #   Market regime detection
│   │   ├── market_structure.py #   BOS / CHOCH
│   │   ├── wyckoff.py          #   Wyckoff phases
│   │   ├── multi_timeframe.py  #   Multi-timeframe (15m, 1h, 1d)
│   │   ├── divergence.py       #   Divergence detection
│   │   ├── volume_profile.py   #   Volume profile
│   │   ├── fair_value_gap.py   #   Fair value gaps
│   │   ├── liquidity.py        #   Liquidity zones
│   │   ├── institutional_flow.py #  Institutional flow
│   │   ├── entry_strategy.py   #   Entry strategy
│   │   ├── risk_management.py  #   Risk management
│   │   ├── verdict.py          #   Final verdict
│   │   ├── summary.py          #   Trade summary
│   │   ├── backtesting.py      #   Backtesting engine
│   │   ├── pattern_history.py  #   Pattern history tracking
│   │   ├── ai_memory.py        #   AI memory context
│   │   ├── calibration.py      #   Auto-calibration
│   │   └── market_context.py   #   Market context
│   ├── indicators/             # Technical indicators
│   │   ├── momentum.py         #   RSI, MACD, etc.
│   │   ├── trend.py            #   Moving averages, Ichimoku
│   │   ├── volatility.py       #   Bollinger, ATR
│   │   ├── volume.py           #   Volume indicators
│   │   ├── oscillators.py      #   Stochastic, etc.
│   │   ├── support_resistance.py #  S/R levels
│   │   └── custom.py           #   Custom indicators
│   ├── scanner/                # Opportunity scanner
│   │   ├── engine.py           #   Scan engine
│   │   ├── analyzer.py         #   Opportunity analyzer
│   │   ├── scheduler.py        #   Adaptive scheduler
│   │   ├── database.py         #   Scanner DB
│   │   ├── opportunity_types.py#   8 opportunity types
│   │   └── validation.py       #   TA + AI validation
│   ├── scheduler/              # Automated jobs
│   │   └── verify_job.py       #   Daily backtesting verification
│   ├── simulator/              # Paper trading
│   │   ├── service.py          #   Business logic
│   │   ├── repository.py       #   Data access
│   │   └── models.py           #   Data models
│   ├── services/               # External services
│   │   ├── ai_service.py       #   Claude AI integration
│   │   ├── data_service.py     #   Market data
│   │   ├── fundamental_service.py # Fundamental data
│   │   ├── macro_service.py    #   Macro indicators
│   │   └── price_service.py    #   Price data
│   ├── auth/                   # Authentication
│   │   ├── jwt_utils.py        #   JWT handling
│   │   ├── decorators.py       #   Auth decorators
│   │   └── dev_routes.py       #   Dev login routes
│   ├── core/                   # Configuration
│   │   ├── config.py           #   App config
│   │   ├── constants.py        #   Constants
│   │   ├── features.py         #   Feature flags
│   │   └── timeframe_config.py #   Timeframe settings
│   └── database/               # SQLite databases
│       ├── auth.db
│       ├── backtesting.db
│       ├── scanner.db
│       └── simulator.db
│
└── frontend/                   # Next.js 16 Application (port 8888)
    ├── package.json            # Frontend dependencies
    └── src/
        ├── app/                # App Router pages
        │   ├── page.tsx        #   Home (main analysis)
        │   ├── dashboard/      #   Backtesting dashboard
        │   ├── analysis/[ticker]/ # Individual analysis
        │   ├── portfolio/      #   Portfolio management
        │   └── login/          #   Login page
        ├── components/         # 36+ React components
        ├── hooks/              # Custom hooks (services, utils, auth)
        ├── services/           # API clients (stockApi, simulatorApi, authApi)
        ├── contexts/           # React contexts (StockAnalysis, Auth)
        └── types/              # TypeScript type definitions
```

---

## Scoring System

| Score  | Rating    | Recommendation |
| ------ | --------- | -------------- |
| 80-100 | Excellent | Strong Buy     |
| 65-79  | Good      | Buy            |
| 50-64  | Neutral   | Hold           |
| 35-49  | Weak      | Sell           |
| 0-34   | Poor      | Strong Sell    |

Scores are computed through 4 layers (base, advanced, composite, fundamental) and refined by pattern history calibration.

---

## Environment Variables

| Variable            | Required | Default        | Description                          |
| ------------------- | -------- | -------------- | ------------------------------------ |
| `ANTHROPIC_API_KEY` | Yes      | -              | Anthropic API key for Claude AI      |
| `FLASK_DEBUG`       | No       | `0`            | Enable Flask debug mode              |
| `JWT_SECRET`        | No       | auto-generated | Secret for JWT token signing         |
| `SMTP_HOST`         | No       | -              | SMTP host for magic link emails      |
| `SMTP_PORT`         | No       | -              | SMTP port                            |
| `SMTP_USER`         | No       | -              | SMTP username                        |
| `SMTP_PASS`         | No       | -              | SMTP password                        |
| `AI_PROVIDER`       | No       | `anthropic`    | AI provider (`anthropic`)               |
| `FRONTEND_URL`      | No       | `http://localhost:8888` | Frontend URL for magic links |

---

## Security

- JWT-based authentication with magic link (passwordless)
- Feature flags with plan-based access control
- Environment variables for all secrets
- CORS protection
- Auto-generated JWT secret in development

---

## License

MIT License - See [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Anthropic](https://www.anthropic.com/) - Claude AI
- [Yahoo Finance](https://finance.yahoo.com/) - Historical price data (yfinance)
- [TradingView](https://www.tradingview.com/) - Lightweight Charts library
- [Next.js](https://nextjs.org/) - React framework
- [Tailwind CSS](https://tailwindcss.com/) - Styling
- [Turborepo](https://turbo.build/) - Monorepo build system
