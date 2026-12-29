# Private Investing: Lock Up Only What the Evidence Supports — code of the Python Code Edition, Volume 11

Author: Jason Lee. Experiment scripts and their output, one folder per chapter.

| Folder | Chapter | Scripts |
|---|---|---|
| `ch01/` | Chapter 1  What This Book Asks | 2 |
| `ch02/` | Chapter 2  How Private Differs from Public Markets | 3 |
| `ch03/` | Chapter 3  What Public Data Can and Cannot Show | 2 |
| `ch04/` | Chapter 4  The Yardsticks of Performance: IRR, TVPI, DPI, RVPI | 2 |
| `ch05/` | Chapter 5  The J-Curve and Cash Flows: Why Money Only Goes Out in the First Years | 2 |
| `ch06/` | Chapter 6  PME Against the Public Market: If the Same Money Had Gone into an Index | 2 |
| `ch07/` | Chapter 7  Private Equity (PE): Reading the Largest Block on Screen | 2 |
| `ch08/` | Chapter 8  Venture Capital (VC): Small, Numerous, and Slow to Come Back | 2 |
| `ch09/` | Chapter 9  Hedge Funds: You Can Redeem, but the Performance Data Is Empty | 2 |
| `ch10/` | Chapter 10  Private Credit and BDCs: NAV on the Books, Price in the Market | 3 |
| `ch11/` | Chapter 11  Private Real Estate and Infrastructure: The Largest Private Block in Korea | 3 |
| `ch12/` | Chapter 12  Secondaries: Buying and Selling Stakes in Funds Already Running | 3 |
| `ch13/` | Chapter 13  The fee waterfall: how gross profit becomes net profit | 3 |
| `ch14/` | Chapter 14  Liquidity, lock-up and borrowing: how long money is tied up, and borrowed money | 3 |
| `ch15/` | Chapter 15  Rates, currency and regimes: how much did private markets react to interest rates | 3 |
| `ch16/` | Chapter 16  Ranking, comparing and profiling names and managers: the window of listed stocks | 2 |
| `ch17/` | Chapter 17  Name risk: drawdown, volatility cone, name-specific risk and time machine | 2 |
| `ch18/` | Chapter 18  Relations: correlation, risk and return, macro correlation and co-movement | 2 |
| `ch19/` | Chapter 19  Market Prices and NAV, Tracking, and Options: What the Market Adds | 3 |
| `ch20/` | Chapter 20  Commitment Portfolio and Overcommitment: In How Many Steps, and How Much to Lock Up | 3 |
| `ch21/` | Chapter 21  Taxes on Private Investing: The Wrapper Decides the Tax | 3 |
| `ch22/` | Chapter 22  Four Profiles and an Easy Start: How to Use This Book and the Site | 3 |
| `ch23/` | Chapter 23  What This Book Cannot Tell You | 3 |

## Running

Python 3.10 or later; see requirements.txt. Some scripts also call Node.js.

```
python -B ch01/<script>.py
```

- Scripts that use synthetic data run on their own. Their numbers are made up by the script and are not real performance.
- Scripts that read the companion site's source need the environment variable `AIPORT_ROOT` (the site's source folder, not included here). Without it, read the saved output in `out/`.
- Educational material, not investment advice.

## License

MIT (LICENSE)
