-- Telecom Subscriber Churn Analysis Solutions
-- PostgreSQL

-- 1. How many subscribers are currently active vs. churned vs. suspended?
-- This is a simple status distribution. It is the first health check for the customer base.
SELECT
    status,
    COUNT(*) AS subscriber_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage_of_total
FROM subscribers
GROUP BY status
ORDER BY subscriber_count DESC;


-- 2. What is the total revenue by plan tier for the last 12 months?
-- Billing rows hold monthly revenue. Subscribers connect each bill to the customer's current plan tier.
SELECT
    p.plan_name,
    ROUND(SUM(b.amount_billed), 2) AS total_revenue,
    COUNT(*) AS bill_count,
    ROUND(AVG(b.amount_billed), 2) AS average_monthly_bill
FROM billing AS b
JOIN subscribers AS s
    ON b.subscriber_id = s.subscriber_id
JOIN plans AS p
    ON s.plan_id = p.plan_id
WHERE b.billing_month >= DATE '2025-06-01'
  AND b.billing_month < DATE '2026-06-01'
GROUP BY p.plan_name
ORDER BY total_revenue DESC;


-- 3. What is the monthly churn rate for each of the last 12 months?
-- The numerator is subscribers who churned in the month.
-- The denominator is subscribers who had already signed up and had not churned before the month started.
WITH months AS (
    SELECT generate_series(DATE '2025-06-01', DATE '2026-05-01', INTERVAL '1 month')::date AS month_start
),
monthly_counts AS (
    SELECT
        m.month_start,
        COUNT(*) FILTER (
            WHERE s.signup_date < m.month_start
              AND (s.churn_date IS NULL OR s.churn_date >= m.month_start)
        ) AS subscribers_at_start,
        COUNT(*) FILTER (
            WHERE s.churn_date >= m.month_start
              AND s.churn_date < m.month_start + INTERVAL '1 month'
        ) AS churned_subscribers
    FROM months AS m
    CROSS JOIN subscribers AS s
    GROUP BY m.month_start
)
SELECT
    month_start,
    subscribers_at_start,
    churned_subscribers,
    ROUND(churned_subscribers * 100.0 / NULLIF(subscribers_at_start, 0), 2) AS churn_rate_pct
FROM monthly_counts
ORDER BY month_start;


-- 4. What is the average revenue per user by plan tier and city?
-- ARPU means total billed revenue divided by the number of distinct subscribers in that segment.
SELECT
    p.plan_name,
    s.city,
    COUNT(DISTINCT s.subscriber_id) AS subscriber_count,
    ROUND(SUM(b.amount_billed), 2) AS total_revenue,
    ROUND(SUM(b.amount_billed) / NULLIF(COUNT(DISTINCT s.subscriber_id), 0), 2) AS arpu
FROM subscribers AS s
JOIN plans AS p
    ON s.plan_id = p.plan_id
JOIN billing AS b
    ON s.subscriber_id = b.subscriber_id
GROUP BY p.plan_name, s.city
ORDER BY arpu DESC, p.plan_name, s.city;


-- 5. Which subscribers exceeded their plan's data limit for 3 or more consecutive months?
-- The first CTE flags months over the plan limit.
-- The later CTEs use ROW_NUMBER to group consecutive over-limit months into streaks.
WITH monthly_usage AS (
    SELECT
        u.subscriber_id,
        u.usage_month,
        u.data_used_gb,
        p.data_limit_gb,
        CASE WHEN u.data_used_gb > p.data_limit_gb THEN 1 ELSE 0 END AS exceeded_limit
    FROM usage_records AS u
    JOIN subscribers AS s
        ON u.subscriber_id = s.subscriber_id
    JOIN plans AS p
        ON s.plan_id = p.plan_id
),
over_limit_months AS (
    SELECT
        subscriber_id,
        usage_month,
        data_used_gb,
        data_limit_gb,
        ROW_NUMBER() OVER (PARTITION BY subscriber_id ORDER BY usage_month) AS rn
    FROM monthly_usage
    WHERE exceeded_limit = 1
),
streaks AS (
    SELECT
        subscriber_id,
        usage_month,
        data_used_gb,
        data_limit_gb,
        usage_month - (rn::int * INTERVAL '1 month') AS streak_group
    FROM over_limit_months
),
qualified_streaks AS (
    SELECT
        subscriber_id,
        MIN(usage_month) AS streak_start,
        MAX(usage_month) AS streak_end,
        COUNT(*) AS consecutive_months,
        ROUND(AVG(data_used_gb), 2) AS avg_data_used_gb,
        ROUND(AVG(data_limit_gb), 2) AS avg_data_limit_gb
    FROM streaks
    GROUP BY subscriber_id, streak_group
    HAVING COUNT(*) >= 3
)
SELECT
    s.subscriber_id,
    s.first_name,
    s.last_name,
    s.status,
    p.plan_name,
    qs.streak_start,
    qs.streak_end,
    qs.consecutive_months,
    qs.avg_data_used_gb,
    qs.avg_data_limit_gb
FROM qualified_streaks AS qs
JOIN subscribers AS s
    ON qs.subscriber_id = s.subscriber_id
JOIN plans AS p
    ON s.plan_id = p.plan_id
ORDER BY qs.consecutive_months DESC, qs.avg_data_used_gb DESC;


-- 6. What was each churned subscriber's tenure, and what is the churn rate by tenure cohort?
-- The first result lists churned subscribers with tenure.
SELECT
    s.subscriber_id,
    s.first_name,
    s.last_name,
    p.plan_name,
    s.signup_date,
    s.churn_date,
    (
        EXTRACT(YEAR FROM AGE(s.churn_date, s.signup_date)) * 12
        + EXTRACT(MONTH FROM AGE(s.churn_date, s.signup_date))
    )::int AS tenure_months
FROM subscribers AS s
JOIN plans AS p
    ON s.plan_id = p.plan_id
WHERE s.status = 'churned'
ORDER BY tenure_months, s.churn_date;

-- 6b. Churn rate by tenure cohort.
-- This summarizes the same idea into interview-friendly customer lifecycle buckets.
WITH subscriber_tenure AS (
    SELECT
        subscriber_id,
        status,
        (
            EXTRACT(YEAR FROM AGE(COALESCE(churn_date, DATE '2026-05-31'), signup_date)) * 12
            + EXTRACT(MONTH FROM AGE(COALESCE(churn_date, DATE '2026-05-31'), signup_date))
        )::int AS tenure_months
    FROM subscribers
),
cohorts AS (
    SELECT
        subscriber_id,
        status,
        CASE
            WHEN tenure_months <= 3 THEN '0-3 months'
            WHEN tenure_months <= 6 THEN '4-6 months'
            WHEN tenure_months <= 12 THEN '7-12 months'
            WHEN tenure_months <= 24 THEN '13-24 months'
            ELSE '25+ months'
        END AS tenure_cohort
    FROM subscriber_tenure
)
SELECT
    tenure_cohort,
    COUNT(*) AS total_subscribers,
    COUNT(*) FILTER (WHERE status = 'churned') AS churned_subscribers,
    ROUND(COUNT(*) FILTER (WHERE status = 'churned') * 100.0 / COUNT(*), 2) AS churn_rate_pct
FROM cohorts
GROUP BY tenure_cohort
ORDER BY
    CASE tenure_cohort
        WHEN '0-3 months' THEN 1
        WHEN '4-6 months' THEN 2
        WHEN '7-12 months' THEN 3
        WHEN '13-24 months' THEN 4
        ELSE 5
    END;


-- 7. Rank cities by churn rate and compare each city to the company average.
-- The company average is calculated once, then CROSS JOINed to every city row.
WITH company_average AS (
    SELECT
        COUNT(*) FILTER (WHERE status = 'churned') * 100.0 / COUNT(*) AS company_churn_rate_pct
    FROM subscribers
),
city_churn AS (
    SELECT
        city,
        COUNT(*) AS total_subscribers,
        COUNT(*) FILTER (WHERE status = 'churned') AS churned_subscribers,
        COUNT(*) FILTER (WHERE status = 'churned') * 100.0 / COUNT(*) AS city_churn_rate_pct
    FROM subscribers
    GROUP BY city
)
SELECT
    RANK() OVER (ORDER BY cc.city_churn_rate_pct DESC) AS city_rank,
    cc.city,
    cc.total_subscribers,
    cc.churned_subscribers,
    ROUND(cc.city_churn_rate_pct, 2) AS city_churn_rate_pct,
    ROUND(ca.company_churn_rate_pct, 2) AS company_churn_rate_pct,
    ROUND(cc.city_churn_rate_pct - ca.company_churn_rate_pct, 2) AS pct_points_vs_company
FROM city_churn AS cc
CROSS JOIN company_average AS ca
ORDER BY city_rank, cc.city;


-- 8. Identify subscribers whose monthly usage is declining for 3 or more consecutive months.
-- LAG compares this month to the prior month. Then the streak logic groups consecutive declines.
WITH usage_with_previous AS (
    SELECT
        subscriber_id,
        usage_month,
        data_used_gb,
        LAG(data_used_gb) OVER (PARTITION BY subscriber_id ORDER BY usage_month) AS previous_month_data_gb
    FROM usage_records
),
decline_months AS (
    SELECT
        subscriber_id,
        usage_month,
        data_used_gb,
        previous_month_data_gb,
        ROW_NUMBER() OVER (PARTITION BY subscriber_id ORDER BY usage_month) AS rn
    FROM usage_with_previous
    WHERE previous_month_data_gb IS NOT NULL
      AND data_used_gb < previous_month_data_gb
),
decline_streaks AS (
    SELECT
        subscriber_id,
        usage_month,
        data_used_gb,
        previous_month_data_gb,
        usage_month - (rn::int * INTERVAL '1 month') AS streak_group
    FROM decline_months
),
qualified_declines AS (
    SELECT
        subscriber_id,
        MIN(usage_month) AS decline_start,
        MAX(usage_month) AS decline_end,
        COUNT(*) AS consecutive_decline_months,
        ROUND(MAX(previous_month_data_gb) - MIN(data_used_gb), 2) AS data_drop_gb
    FROM decline_streaks
    GROUP BY subscriber_id, streak_group
    HAVING COUNT(*) >= 3
)
SELECT
    s.subscriber_id,
    s.first_name,
    s.last_name,
    s.status,
    p.plan_name,
    qd.decline_start,
    qd.decline_end,
    qd.consecutive_decline_months,
    qd.data_drop_gb
FROM qualified_declines AS qd
JOIN subscribers AS s
    ON qd.subscriber_id = s.subscriber_id
JOIN plans AS p
    ON s.plan_id = p.plan_id
ORDER BY qd.consecutive_decline_months DESC, qd.data_drop_gb DESC;


-- 9. For subscribers who downgraded, what percentage churned within 90 days?
-- This compares post-downgrade churn to the overall baseline churn rate.
WITH downgrades AS (
    SELECT
        pc.subscriber_id,
        pc.change_date,
        s.churn_date,
        CASE
            WHEN s.churn_date > pc.change_date
             AND s.churn_date <= pc.change_date + INTERVAL '90 days'
            THEN 1
            ELSE 0
        END AS churned_within_90_days
    FROM plan_changes AS pc
    JOIN subscribers AS s
        ON pc.subscriber_id = s.subscriber_id
    WHERE pc.change_type = 'downgrade'
),
baseline AS (
    SELECT
        COUNT(*) FILTER (WHERE status = 'churned') * 100.0 / COUNT(*) AS baseline_churn_rate_pct
    FROM subscribers
)
SELECT
    COUNT(*) AS downgraded_subscribers,
    SUM(churned_within_90_days) AS churned_within_90_days,
    ROUND(SUM(churned_within_90_days) * 100.0 / NULLIF(COUNT(*), 0), 2) AS downgrade_90_day_churn_rate_pct,
    ROUND(MAX(baseline.baseline_churn_rate_pct), 2) AS baseline_churn_rate_pct,
    ROUND(
        (SUM(churned_within_90_days) * 100.0 / NULLIF(COUNT(*), 0))
        - MAX(baseline.baseline_churn_rate_pct),
        2
    ) AS pct_points_vs_baseline
FROM downgrades
CROSS JOIN baseline;


-- 10. Build a churn-risk flag for active subscribers.
-- The score combines payment risk, support friction, usage decline, data overuse, and early tenure.
WITH active_subscribers AS (
    SELECT
        s.subscriber_id,
        s.first_name,
        s.last_name,
        s.email,
        s.city,
        s.signup_date,
        p.plan_name,
        p.data_limit_gb,
        (
            EXTRACT(YEAR FROM AGE(DATE '2026-05-31', s.signup_date)) * 12
            + EXTRACT(MONTH FROM AGE(DATE '2026-05-31', s.signup_date))
        )::int AS tenure_months
    FROM subscribers AS s
    JOIN plans AS p
        ON s.plan_id = p.plan_id
    WHERE s.status = 'active'
),
recent_billing AS (
    SELECT
        subscriber_id,
        COUNT(*) FILTER (WHERE overdue_flag) AS overdue_months_last_6,
        SUM(amount_billed - amount_paid) AS unpaid_balance
    FROM billing
    WHERE billing_month >= DATE '2025-12-01'
    GROUP BY subscriber_id
),
recent_support AS (
    SELECT
        subscriber_id,
        COUNT(*) AS support_contacts_last_6,
        COUNT(*) FILTER (WHERE category = 'cancellation request') AS cancellation_requests_last_6,
        COUNT(*) FILTER (WHERE resolved = false) AS unresolved_contacts_last_6
    FROM support_interactions
    WHERE interaction_date >= DATE '2025-12-01'
    GROUP BY subscriber_id
),
recent_usage AS (
    SELECT
        u.subscriber_id,
        COUNT(*) FILTER (WHERE u.data_used_gb > a.data_limit_gb) AS over_limit_months_last_6,
        ROUND(AVG(u.data_used_gb), 2) AS avg_data_used_last_6
    FROM usage_records AS u
    JOIN active_subscribers AS a
        ON u.subscriber_id = a.subscriber_id
    WHERE u.usage_month >= DATE '2025-12-01'
    GROUP BY u.subscriber_id
),
usage_decline AS (
    SELECT
        subscriber_id,
        COUNT(*) FILTER (WHERE data_used_gb < previous_data_used_gb) AS declining_months_last_6
    FROM (
        SELECT
            subscriber_id,
            usage_month,
            data_used_gb,
            LAG(data_used_gb) OVER (PARTITION BY subscriber_id ORDER BY usage_month) AS previous_data_used_gb
        FROM usage_records
        WHERE usage_month >= DATE '2025-11-01'
    ) AS usage_with_lag
    WHERE usage_month >= DATE '2025-12-01'
    GROUP BY subscriber_id
),
risk_scoring AS (
    SELECT
        a.subscriber_id,
        a.first_name,
        a.last_name,
        a.email,
        a.city,
        a.plan_name,
        a.tenure_months,
        COALESCE(rb.overdue_months_last_6, 0) AS overdue_months_last_6,
        COALESCE(rb.unpaid_balance, 0) AS unpaid_balance,
        COALESCE(rs.support_contacts_last_6, 0) AS support_contacts_last_6,
        COALESCE(rs.cancellation_requests_last_6, 0) AS cancellation_requests_last_6,
        COALESCE(rs.unresolved_contacts_last_6, 0) AS unresolved_contacts_last_6,
        COALESCE(ru.over_limit_months_last_6, 0) AS over_limit_months_last_6,
        COALESCE(ud.declining_months_last_6, 0) AS declining_months_last_6,
        (
            CASE WHEN COALESCE(rb.overdue_months_last_6, 0) >= 2 THEN 30 ELSE 0 END
            + CASE WHEN COALESCE(rb.unpaid_balance, 0) > 0 THEN 20 ELSE 0 END
            + CASE WHEN COALESCE(rs.support_contacts_last_6, 0) >= 3 THEN 20 ELSE 0 END
            + CASE WHEN COALESCE(rs.cancellation_requests_last_6, 0) >= 1 THEN 25 ELSE 0 END
            + CASE WHEN COALESCE(rs.unresolved_contacts_last_6, 0) >= 1 THEN 10 ELSE 0 END
            + CASE WHEN COALESCE(ru.over_limit_months_last_6, 0) >= 3 THEN 15 ELSE 0 END
            + CASE WHEN COALESCE(ud.declining_months_last_6, 0) >= 3 THEN 10 ELSE 0 END
            + CASE WHEN a.tenure_months <= 6 THEN 15 ELSE 0 END
        ) AS risk_score
    FROM active_subscribers AS a
    LEFT JOIN recent_billing AS rb
        ON a.subscriber_id = rb.subscriber_id
    LEFT JOIN recent_support AS rs
        ON a.subscriber_id = rs.subscriber_id
    LEFT JOIN recent_usage AS ru
        ON a.subscriber_id = ru.subscriber_id
    LEFT JOIN usage_decline AS ud
        ON a.subscriber_id = ud.subscriber_id
)
SELECT
    subscriber_id,
    first_name,
    last_name,
    email,
    city,
    plan_name,
    tenure_months,
    overdue_months_last_6,
    unpaid_balance,
    support_contacts_last_6,
    cancellation_requests_last_6,
    unresolved_contacts_last_6,
    over_limit_months_last_6,
    declining_months_last_6,
    risk_score,
    CASE
        WHEN risk_score >= 70 THEN 'High'
        WHEN risk_score >= 35 THEN 'Medium'
        ELSE 'Low'
    END AS churn_risk
FROM risk_scoring
ORDER BY risk_score DESC, unpaid_balance DESC, support_contacts_last_6 DESC
LIMIT 50;
