# Architecture overview

```mermaid
flowchart TD
    A[QuantSyntara] --> B[QUANTCORE - C++17]
    A --> C[LATENCYX - C++17]
    A --> D[ARBITRIX - Python]
    A --> E[VOLTERRA - Python]
    A --> F[QUANTUMEDGE - Python]
    B --> G[Price-time-priority matching]
    C --> H[Local timing and CSV summary]
    D --> I[OLS, spread, rolling z-score]
    E --> J[Black-Scholes, Greeks, binomial tree]
    F --> K[GBM Monte Carlo, VaR and CVaR]
```

The modules are independent educational components. They do not share a live market-data feed, execution gateway, database, or broker connection.
