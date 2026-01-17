🚀 Mean Reversion in F&O — A Systematic, Multi-Timeframe Quant Project
I recently built a rule-based mean reversion trading system for NSE F&O stocks, designed and tested entirely in Python with a focus on risk control, data integrity, and portfolio-level execution.
This was not just a strategy idea — it was a complete research-to-execution pipeline.

🧠 Strategy Philosophy — Why Mean Reversion?
Mean reversion works best when the broader trend is strong, but price temporarily deviates due to short-term volatility.
Instead of fighting momentum, the system aligns with higher-timeframe strength and enters only on controlled pullbacks.

⏱ Multi-Timeframe Structure (Core Edge)

>>Higher Timeframe (4-Hour): Direction & Strength
RSI
RSI > 70 → bullish regime (long bias)
RSI < 30 → bearish regime (short bias)
ADX > 40
Confirms a strong, established trend
Supertrend
Used as a directional trend filter to avoid counter-trend trades
>>Lower Timeframe (15-Minute): Entry Precision
ADX > 20
Ensures sufficient intraday momentum
Bollinger Bands
Long entry at Lower Band
Short entry at Upper Band
This ensures entries only occur when price is temporarily stretched, not random.

🎯 Trade Execution Logic

>>Long Trade Conditions
4H RSI > 70
4H ADX > 40
Supertrend shows uptrend (HTF)
15M ADX > 20
Price touches lower Bollinger band
>>Short Trade Conditions
Exact inverse logic
This structure avoids:
❌ Range-bound noise
❌ Over-trading
❌ Counter-trend entries

🛡 Risk Management (Non-Negotiable)

Risk per trade: 3% of allocated capital
Capital per stock: 30% of total portfolio
Stop-loss:
Entry ± 6 × ATR (volatility-adjusted)
Take-profit:
Mean reversion to the opposite Bollinger band
One trade per stock per day
Prevents revenge trading and signal clustering
This ensures position size is calculated mathematically, not emotionally.

