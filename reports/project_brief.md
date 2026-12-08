# Project brief: PesaPap retention and reliability (Track B, Fintech and Mobile Money)

| | |
|---|---|
| **Analyst** | Daniel Kinara Osoro (Dann) |
| **Stakeholder** | Head of Growth, PesaPap (a fictional Kenyan mobile-money app) |
| **Instructor sign-off** | _(date and initials after Day-1 check-in)_ |

## Business question
Which acquisition channels bring users who stay and spend, and how much do failed transactions in a user's first weeks hurt retention?

## Decision this analysis informs
Where to put the next quarter's growth effort: (a) which acquisition channels to grow, and (b) whether to fund a reliability fix for failed transactions, and where first.

## Analytical questions
1. How are new users, active users, GMV and failure rate trending month by month?
2. Which acquisition channels have the best day-90 retention and spend per user?
3. Where (county, device) do transactions fail most?
4. Do users who hit a failed transaction in their first 14 days stay less often?
5. How big is the prize if we act, and how certain are we?

## Success criteria
* **Analysis:** every number reproducible from `data/generate_data.py` (seed 2026) through the three notebooks; at least one statistical test with a plain-language interpretation; a recommendation with sized impact and stated limits.
* **KPI targets (proposed with the stakeholder):** failure rate 7.0% or lower; 14-day activation 90% or higher; day-90 retention 45% or higher; early-failure exposure 25% or lower; missing amounts 1.0% or lower.

## Data and ethics (summary; full statement in `data/README.md`)
Synthetic data, no real person. Phone numbers are hashed with a salt, published aggregates hide cells under 30 transactions, and design follows the principles of the Kenya Data Protection Act 2019 (purpose limitation, data minimisation).
