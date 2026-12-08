# Executive summary: PesaPap retention and reliability

**For:** Head of Growth, PesaPap (fictional client) · **From:** Daniel Kinara Osoro · **Data:** synthetic, 5,985 users, 53,692 transactions, Jan to Nov 2026

## The Big Idea
Put new-user effort where users stay and protect their first two weeks: moving acquisition toward agent referrals and cutting early failed transactions (starting in Turkana and on feature phones) is worth about KES 1.6M to KES 3.1M of GMV a year (2% to 4% of annual GMV).

## What we found
1. **Channel decides who stays.** Day-90 retention is 52% for Agent referral users and 20% for Social ads users (95% interval for the gap: about 29 to 35 points). Agent referral users also spend 3.9x more in KES per user (KES 19,164 vs KES 4,901).
2. **The first two weeks matter.** 35% of users hit a failed transaction in their first 14 days. They are retained at day 90 at 34.6% versus 40.8% for everyone else, a gap of 6.2 points (95% interval 3.7 to 8.8; p < 0.001).
3. **Failures cluster.** Turkana fails 18.8% of transactions against 8.1% elsewhere, and feature phones fail 14.6% against 6.9% on smartphones. Turkana is worse on both device types, so it is not only a device effect.
4. **Three headline KPIs are off target:** failure rate 9.2% (target 7.0% or lower), day-90 retention 38.6% (target 45% or higher), early-failure exposure 35.2% (target 25% or lower).

## Recommendations
| # | Action | Owner | Measure of success |
|---|---|---|---|
| 1 | Pilot moving 10% of Social ads signup effort to agent referrals for one quarter; track cost per retained user | Head of Growth | Day-90 retention of the pilot group at 45% or higher, with cost per retained user no worse than ads |
| 2 | Run a randomised pilot on new users in Turkana and on feature phones: automatic retry and priority support for any failed transaction in the first 14 days | Product and Operations | Early-failure exposure down to 25% or lower; retention gap versus control measured |
| 3 | Investigate Turkana network and agent liquidity with Operations | Operations | Turkana failure rate cut from 19% to 12% or lower within a quarter |
| 4 | Review the KPI dashboard monthly using the written KPI definitions | Analytics | Scorecard reviewed every month |

## Impact (estimates under stated assumptions)
| Scenario | Base case (GMV per year) | Cautious case (half the effect) |
|---|---|---|
| A. Halve first-14-day failures | KES 375K | KES 187K |
| B. Turkana failures to national rate | KES 438K | KES 219K |
| C. Shift 10% of Social ads signups to Agent referral | KES 2.3M | KES 1.2M |

Annualised GMV from the observed 11 months is KES 74.7M. The scenarios overlap a little, so treat the total of KES 1.6M to KES 3.1M as an order of magnitude, not a forecast. GMV is payment value processed, not PesaPap revenue.

## Limitations
* The data is synthetic; real users may behave differently.
* The early-failure link is an association. Only a randomised pilot (recommendation 2) proves it is a cause. It was not seen in USSD promo users.
* No acquisition cost or referral-capacity data, so recommendation 1 shows the revenue side only.
* Signups end on 31 Aug 2026, so the September to November fall in monthly GMV is ageing, not a business decline.
* 0.8% of amounts are missing and were not guessed; phone numbers were replaced by salted hashes.

*Evidence: `notebooks/03_analysis.ipynb`; definitions in the KPI scorecard; all numbers in `reports/key_numbers.json`.*
