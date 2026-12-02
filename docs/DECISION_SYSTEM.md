# How the System Decides Whether to Buy or Not

Goal: understand the decision flow so that simulations can be created and consistency can be measured.

---

## Summary in 30 seconds

The system analyzes a stock and generates a **score from 0 to 100**.
This score becomes a **recommendation** (buy, wait, avoid) and a **star rating** (1 to 5).
Before delivering the result, a **veto system** can block the recommendation if it detects high risk.

```
Stock data → 5 score categories → Score (0-100) → Recommendation + Stars → Veto (yes/no) → Final result
```

---

## Step 1: The Base Score (0 to 100)

Starts at **50** (neutral). Five categories add or subtract points:

| Category     | What it measures                                  | Weight varies with |
| ------------ | ------------------------------------------------- | ------------------ |
| Momentum     | Stock is "expensive" or "cheap" in the short term | -40 to +40 pts     |
| Trend        | Price is rising or falling consistently           | -45 to +45 pts     |
| Volume       | Strong buying or selling pressure                 | -45 to +45 pts     |
| Volatility   | Price is swinging a lot or a little               | -30 to +30 pts     |
| Patterns     | Classic chart formations (bullish or bearish)     | -20 to +20 pts     |

Each category has internal rules built on technical indicators. What matters for the simulation:
**positive points = bullish signals, negative points = bearish signals.**

### Category weights change with the context

The system detects the current market "regime" and adjusts the weights:

| Market regime | Trend weighs | Momentum weighs | Volume weighs |
| ------------- | ------------ | --------------- | ------------- |
| Rising        | 40%          | 20%             | 20%           |
| Falling       | 40%          | 20%             | 20%           |
| Sideways      | 15%          | 35%             | 20%           |
| Volatile      | 20%          | 25%             | 25%           |

**Base score = 50 + weighted sum of the categories** (clamped between 0 and 100)

---

## Step 2: Confluence Vote (+/- 15 points)

10 indicators "vote" on whether the stock is good or bad. Each vote has a weight.

If the majority votes up → bonus of up to +15 points.
If the majority votes down → penalty of up to -15 points.
If divided → little or no adjustment.

**Post-confluence score = base score + confluence bonus** (clamped 0-100)

---

## Step 3: Advanced Modifiers (+/- 35 points)

Five extra analyses adjust the score:

1. **Market structure** — are tops and bottoms rising? (bullish) or falling? (bearish)
2. **Regime** — extra confirmation of the market direction
3. **Volume profile** — is price in a "fair value" zone or outside it
4. **Liquidity** — is there a liquidity trap? institutional risk?
5. **Price gaps** — are there gaps in the chart that tend to get filled

Sum of the 5 modifiers: capped at **-35 to +35 points**.

**Final score = post-confluence score + advanced modifiers** (clamped 0-100)

---

## Step 4: Score Becomes a Recommendation

| Final score | Recommendation | Stars | Meaning                       |
| ----------- | -------------- | ----- | ----------------------------- |
| >= 65       | STRONG BUY (COMPRA FORTE) | 5 | Everything points up   |
| 55 to 64    | BUY (COMPRA)   | 4     | Most signals are positive     |
| 45 to 54    | WAIT (AGUARDAR) | 3    | Mixed signals                 |
| 38 to 44    | WAIT (AGUARDAR) | 2    | More risk than opportunity    |
| < 38        | AVOID (EVITAR) | 1     | Negative signals dominate     |

---

## Step 5: Veto System (can block everything)

Even with a high score, the system can **veto** the purchase if it detects dangerous combinations.
No single factor triggers a veto — it takes multiple aligned signals.

### Normal vetoes (downgrade to WAIT, max 3 stars):

| Veto                | Condition                                                              |
| ------------------- | ---------------------------------------------------------------------- |
| Bearish combo       | Bearish structure + Falling regime + Selling volume                    |
| Liquidity trap      | High liquidity risk + Volatile market                                  |
| Extreme overbought  | RSI indicator > 80 + Price >15% above the average + No bullish structure |

### Critical vetoes (force AVOID, 1 star):

| Veto          | Condition                                                        |
| ------------- | ---------------------------------------------------------------- |
| Everything bearish | Structure + Regime + Liquidity + Stop-loss hunting = all negative |
| Extreme risk  | 5 or more risk factors active at the same time                   |

---

## Step 6: Conviction and Alignment

After everything, the system generates two quality indicators:

### Conviction (how confident the system is)

| Condition            | Conviction |
| -------------------- | ---------- |
| Buy + score >= 75    | STRONG (FORTE) |
| Buy + score >= 65    | MODERATE (MODERADO) |
| Buy + score < 65     | WEAK (FRACO) |
| Avoid + score < 25   | STRONG (FORTE) |
| Any other case       | MODERATE (MODERADO) |

### Alignment (do the signals agree with each other?)

| % of sources agreeing | Alignment        |
| --------------------- | ---------------- |
| >= 85%                | ALIGNED          |
| >= 60%                | MOSTLY ALIGNED   |
| >= 40%                | DIVERGENT        |
| < 40%                 | CONFLICTING      |

---

## Step 7: Automatic Calibration

The system checks weekly whether the thresholds are good:

- Looks at past recommendations and whether they were right or wrong
- If the hit rate is low, **raises the buy threshold** (becomes more demanding)
- Needs at least 10 verified analyses before adjusting
- Buy threshold can vary from 55 to 65 (default 55)

---

## Full Flow (Mermaid)

```
Base Score (50 +/- categories)
       |
   Confluence (+/- 15)
       |
   Advanced Modifiers (+/- 35)
       |
   Final Score (0-100)
       |
   Recommendation (COMPRA_FORTE / COMPRA / AGUARDAR / EVITAR)
       |
   Veto? ──yes──> Downgrade or block
       |
   Conviction + Alignment
       |
   Final result for the user
```

---

## How to use this for Simulation

### What to simulate

The system has clear, discrete outputs. For each analyzed stock you have:

| Field            | Type    | Possible values                                               |
| ---------------- | ------- | ------------------------------------------------------------- |
| `score`          | int     | 0 to 100                                                      |
| `recommendation` | string  | COMPRA_FORTE, COMPRA, AGUARDAR, EVITAR                        |
| `stars`          | int     | 1 to 5                                                        |
| `conviction`     | string  | FORTE, MODERADO, FRACO                                        |
| `alignment`      | string  | ALIGNED, MOSTLY_ALIGNED, DIVERGENT, CONFLICTING               |
| `veto_active`    | bool    | true/false                                                    |
| `veto_critical`  | bool    | true/false                                                    |
| `risk_level`     | string  | BAIXO, MEDIO, ALTO, CRITICO                                   |
| `entry_zone`     | [float] | [min_price, max_price] suggested for entry                    |
| `targets`        | [float] | up to 3 price targets                                         |
| `stop_loss`      | float   | exit price if things go wrong                                 |
| `risk_reward`    | float   | risk/reward ratio (e.g. 2.5 = wins 2.5x what it risks)        |

### Suggested simulation scenarios

1. **By score range**: simulate buying all stocks with score >= X (test X = 55, 60, 65, 70, 75)
2. **By stars**: only buy 4+ stars vs 3+ stars — which performs better?
3. **By conviction**: FORTE vs MODERADO vs FRACO — does consistency change?
4. **By alignment**: ALIGNED vs MOSTLY_ALIGNED — measures whether agreeing signals give better results
5. **With/without veto**: does the veto really protect? compare results with the veto active vs ignoring it
6. **By market type**: filter by regime (rising, sideways, volatile) and see where the system is most accurate
7. **Minimum risk/reward**: only enter if risk_reward >= 2.0 (or 1.5, or 3.0)
8. **Combinations**: score >= 65 + FORTE conviction + ALIGNED alignment — the "maximum filter"

### How to measure results

For each simulation, check **after N days** (5, 10, 20 days):

- Did the price go up or down?
- Did it hit any target?
- Was the stop loss triggered?
- Average percentage return

### Consistency metrics

| Metric          | Formula                                             |
| --------------- | --------------------------------------------------- |
| Win Rate        | wins / total trades                                 |
| Avg Return      | average % return of all trades                      |
| Profit Factor   | sum of gains / sum of losses                        |
| Max Drawdown    | longest streak of consecutive losses                |
| Simplified Sharpe | mean return / standard deviation of returns       |
| Expectancy      | (win_rate _ avg_gain) - ((1 - win_rate) _ avg_loss) |

---

## Data already in the database

The system already records recommendations and verifications in SQLite (`backtesting.db`):

- `recommendations` — each analysis performed (symbol, score, recommendation, stars, entry_price, targets, stop_loss, created_at)
- `recommendation_verifications` — automatic verification after N days (price_after_5d, price_after_10d, hit_target, hit_stop)
- `accuracy_stats` — aggregated statistics by score range
- `calibration_params` — automatically calibrated thresholds

The scanner also records detected opportunities (`scanner.db`) with type, score, confidence and urgency.
