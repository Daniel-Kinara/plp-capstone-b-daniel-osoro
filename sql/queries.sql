-- =====================================================================
-- PesaPap capstone: SQL queries (SQLite). Database: data/pesapap.db
-- Notebook 03 reads this file and runs each block with pd.read_sql.
-- Blocks are separated by lines of the form:  -- ### block_name
-- KPI definitions: success = status 'success'; GMV = SUM(amount) of successful
-- transactions with a known amount; day-90 retained = at least one successful
-- transaction 61-90 days after signup (only users with 90+ days of history).
-- =====================================================================


-- ### q1_monthly_trend
-- Business question: how are new users, active users, GMV and failure rate moving
-- month by month, and how fast is GMV growing? (CTE + LAG + CASE WHEN)
WITH monthly AS (
    SELECT strftime('%Y-%m', txn_date)                              AS month,
           COUNT(*)                                                 AS txns,
           SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END)       AS failed_txns,
           COUNT(DISTINCT CASE WHEN status = 'success' THEN user_id END) AS active_users,
           SUM(CASE WHEN status = 'success' THEN amount END)        AS gmv
    FROM transactions
    GROUP BY month
)
SELECT month, txns, active_users, ROUND(gmv, 0) AS gmv,
       ROUND(100.0 * failed_txns / txns, 2)                         AS failure_rate_pct,
       ROUND(100.0 * (gmv - LAG(gmv) OVER (ORDER BY month))
             / LAG(gmv) OVER (ORDER BY month), 1)                   AS gmv_mom_pct,
       CASE WHEN LAG(gmv) OVER (ORDER BY month) IS NULL THEN 'First month'
            WHEN gmv > LAG(gmv) OVER (ORDER BY month) THEN 'Growth'
            ELSE 'Decline' END                                      AS trend
FROM monthly
ORDER BY month;


-- ### q2_channel_scorecard
-- Business question: which acquisition channels bring users who stay and spend?
-- JOIN + GROUP BY + HAVING (channels with fewer than 30 users are suppressed).
SELECT u.acquisition_channel,
       COUNT(DISTINCT u.user_id)                                    AS users,
       COUNT(DISTINCT CASE WHEN t.status = 'success' THEN u.user_id END) AS ever_active_users,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN t.status = 'success' THEN u.user_id END)
             / COUNT(DISTINCT u.user_id), 1)                        AS activation_pct,
       ROUND(SUM(CASE WHEN t.status = 'success' THEN t.amount END), 0) AS gmv,
       ROUND(SUM(CASE WHEN t.status = 'success' THEN t.amount END)
             / COUNT(DISTINCT u.user_id), 0)                        AS gmv_per_user,
       ROUND(100.0 * SUM(CASE WHEN t.status = 'failed' THEN 1 ELSE 0 END) / COUNT(t.txn_id), 2) AS failure_rate_pct
FROM users u
LEFT JOIN transactions t ON t.user_id = u.user_id
GROUP BY u.acquisition_channel
HAVING COUNT(DISTINCT u.user_id) >= 30
ORDER BY gmv_per_user DESC;


-- ### q3_county_failures
-- Business question: where do transactions fail most? JOIN to counties (region),
-- GROUP BY + HAVING (at least 200 transactions) + RANK window function.
SELECT u.county, c.region,
       COUNT(*)                                                    AS txns,
       SUM(CASE WHEN t.status = 'failed' THEN 1 ELSE 0 END)        AS failed,
       ROUND(100.0 * SUM(CASE WHEN t.status = 'failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct,
       RANK() OVER (ORDER BY 1.0 * SUM(CASE WHEN t.status = 'failed' THEN 1 ELSE 0 END) / COUNT(*) DESC) AS failure_rank
FROM transactions t
JOIN users u         ON u.user_id = t.user_id
LEFT JOIN counties c ON c.county = u.county
GROUP BY u.county, c.region
HAVING COUNT(*) >= 200
ORDER BY failure_rank;


-- ### q4_top_users_per_channel
-- Business question: who are the three highest-value users in each channel?
-- Window function ROW_NUMBER() PARTITION BY channel inside a CTE (pseudonymised IDs only).
WITH user_value AS (
    SELECT u.user_hash, u.acquisition_channel,
           COUNT(*) AS successful_txns, SUM(t.amount) AS gmv
    FROM transactions t
    JOIN users u ON u.user_id = t.user_id
    WHERE t.status = 'success'
    GROUP BY u.user_hash, u.acquisition_channel
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY acquisition_channel ORDER BY gmv DESC) AS rn
    FROM user_value
)
SELECT acquisition_channel, rn AS rank_in_channel, user_hash, successful_txns, ROUND(gmv, 0) AS gmv
FROM ranked
WHERE rn <= 3
ORDER BY acquisition_channel, rn;


-- ### q5_early_failure_retention
-- Business question: do users who hit a failed transaction in their first 14 days
-- stay less often at day 90? CTE flags each eligible user, then compares the groups.
WITH eligible AS (
    SELECT user_id, signup_date FROM users
    WHERE signup_date <= date('2026-11-30', '-90 days')
), flags AS (
    SELECT e.user_id,
           MAX(CASE WHEN t.status = 'failed'
                     AND julianday(t.txn_date) - julianday(e.signup_date) < 14 THEN 1 ELSE 0 END) AS early_failure,
           MAX(CASE WHEN t.status = 'success'
                     AND julianday(t.txn_date) - julianday(e.signup_date) BETWEEN 61 AND 90 THEN 1 ELSE 0 END) AS retained_d90
    FROM eligible e
    LEFT JOIN transactions t ON t.user_id = e.user_id
    GROUP BY e.user_id
)
SELECT CASE early_failure WHEN 1 THEN 'Failed txn in first 14 days' ELSE 'No early failure' END AS early_group,
       COUNT(*)                                  AS users,
       SUM(retained_d90)                         AS retained,
       ROUND(100.0 * SUM(retained_d90) / COUNT(*), 1) AS retention_d90_pct
FROM flags
GROUP BY early_failure
ORDER BY early_failure;


-- ### q6_product_mix
-- Business question: which products drive value and how large is a typical ticket?
SELECT product,
       COUNT(*)                                   AS successful_txns,
       ROUND(SUM(amount), 0)                      AS gmv,
       ROUND(AVG(amount), 0)                      AS avg_ticket,
       ROUND(100.0 * SUM(amount) / (SELECT SUM(amount) FROM transactions WHERE status = 'success'), 1) AS pct_of_gmv
FROM transactions
WHERE status = 'success'
GROUP BY product
ORDER BY gmv DESC;


-- ### q7_device_failure
-- Business question: do feature-phone users fail more often than smartphone users?
SELECT u.device_type,
       COUNT(*) AS txns,
       SUM(CASE WHEN t.status = 'failed' THEN 1 ELSE 0 END) AS failed,
       ROUND(100.0 * SUM(CASE WHEN t.status = 'failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct
FROM transactions t
JOIN users u ON u.user_id = t.user_id
GROUP BY u.device_type
ORDER BY failure_rate_pct DESC;


-- ### load_users
-- Load all users for customer-level work in pandas (no phone numbers; hashed id only).
SELECT u.user_id, u.user_hash, u.signup_date, u.county, c.region, u.acquisition_channel, u.device_type
FROM users u LEFT JOIN counties c ON c.county = u.county;


-- ### load_txns
-- Load all clean transactions for KPIs, cohorts and statistical tests.
SELECT txn_id, user_id, txn_date, product, amount, status, amount_missing, amount_invalid
FROM transactions;
