-- Application Support Ticket Analytics Solutions
-- PostgreSQL

-- 1. How many tickets are currently open, in progress, resolved, and escalated?
SELECT
    status,
    COUNT(*) AS ticket_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage_of_total
FROM tickets
GROUP BY status
ORDER BY ticket_count DESC;


-- 2. What is the total ticket count by category?
SELECT
    c.category_name,
    COUNT(*) AS ticket_count
FROM tickets AS t
JOIN categories AS c
    ON t.category_id = c.category_id
GROUP BY c.category_name
ORDER BY ticket_count DESC;


-- 3. What is the SLA breach rate by priority level?
-- A breach means a resolved ticket took longer than the priority's resolution target.
SELECT
    t.priority,
    COUNT(*) FILTER (WHERE t.resolved_at IS NOT NULL) AS resolved_tickets,
    COUNT(*) FILTER (
        WHERE t.resolved_at IS NOT NULL
          AND EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 60 > s.resolution_target_minutes
    ) AS breached_tickets,
    ROUND(
        COUNT(*) FILTER (
            WHERE t.resolved_at IS NOT NULL
              AND EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 60 > s.resolution_target_minutes
        ) * 100.0 / NULLIF(COUNT(*) FILTER (WHERE t.resolved_at IS NOT NULL), 0),
        2
    ) AS breach_rate_pct
FROM tickets AS t
JOIN sla_rules AS s
    ON t.priority = s.priority
GROUP BY t.priority
ORDER BY t.priority;


-- 4. What is the average resolution time by category?
SELECT
    c.category_name,
    COUNT(*) FILTER (WHERE t.resolved_at IS NOT NULL) AS resolved_tickets,
    ROUND(AVG(EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 3600), 2) AS avg_resolution_hours
FROM tickets AS t
JOIN categories AS c
    ON t.category_id = c.category_id
WHERE t.resolved_at IS NOT NULL
GROUP BY c.category_name
ORDER BY avg_resolution_hours DESC;


-- 5. What is ticket volume by day-of-week and hour-of-day?
SELECT
    EXTRACT(DOW FROM created_at)::int AS day_of_week_num,
    TO_CHAR(created_at, 'Day') AS day_of_week,
    EXTRACT(HOUR FROM created_at)::int AS hour_of_day,
    COUNT(*) AS ticket_count
FROM tickets
GROUP BY day_of_week_num, day_of_week, hour_of_day
ORDER BY day_of_week_num, hour_of_day;


-- 6. Agent performance report ranked by SLA compliance.
WITH ticket_metrics AS (
    SELECT
        t.ticket_id,
        t.assigned_agent_id,
        t.resolved_at,
        EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 3600 AS resolution_hours,
        CASE
            WHEN t.resolved_at IS NOT NULL
             AND EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 60 > s.resolution_target_minutes
            THEN 1 ELSE 0
        END AS sla_breached,
        CASE WHEN e.ticket_id IS NULL AND t.resolved_at IS NOT NULL THEN 1 ELSE 0 END AS first_contact_resolved
    FROM tickets AS t
    JOIN sla_rules AS s
        ON t.priority = s.priority
    LEFT JOIN escalations AS e
        ON t.ticket_id = e.ticket_id
)
SELECT
    RANK() OVER (
        ORDER BY
            COUNT(*) FILTER (WHERE resolved_at IS NOT NULL AND sla_breached = 0) * 100.0
            / NULLIF(COUNT(*) FILTER (WHERE resolved_at IS NOT NULL), 0) DESC
    ) AS sla_compliance_rank,
    a.agent_name,
    a.team,
    COUNT(*) AS total_tickets_handled,
    ROUND(AVG(resolution_hours) FILTER (WHERE resolved_at IS NOT NULL), 2) AS avg_resolution_hours,
    ROUND(SUM(sla_breached) * 100.0 / NULLIF(COUNT(*) FILTER (WHERE resolved_at IS NOT NULL), 0), 2) AS sla_breach_rate_pct,
    ROUND(SUM(first_contact_resolved) * 100.0 / NULLIF(COUNT(*) FILTER (WHERE resolved_at IS NOT NULL), 0), 2) AS first_contact_resolution_pct
FROM ticket_metrics AS tm
JOIN agents AS a
    ON tm.assigned_agent_id = a.agent_id
GROUP BY a.agent_name, a.team
ORDER BY sla_compliance_rank, total_tickets_handled DESC;


-- 7. Weekly rolling average resolution time.
WITH weekly_resolution AS (
    SELECT
        DATE_TRUNC('week', created_at)::date AS week_start,
        AVG(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600) AS avg_resolution_hours
    FROM tickets
    WHERE resolved_at IS NOT NULL
    GROUP BY DATE_TRUNC('week', created_at)::date
)
SELECT
    week_start,
    ROUND(avg_resolution_hours, 2) AS avg_resolution_hours,
    ROUND(
        AVG(avg_resolution_hours) OVER (
            ORDER BY week_start
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS four_week_rolling_avg_hours
FROM weekly_resolution
ORDER BY week_start;


-- 8. Categories where volume is increasing month-over-month for 3+ consecutive months.
WITH monthly_volume AS (
    SELECT
        c.category_name,
        DATE_TRUNC('month', t.created_at)::date AS month_start,
        COUNT(*) AS ticket_count
    FROM tickets AS t
    JOIN categories AS c
        ON t.category_id = c.category_id
    GROUP BY c.category_name, DATE_TRUNC('month', t.created_at)::date
),
volume_with_lag AS (
    SELECT
        category_name,
        month_start,
        ticket_count,
        LAG(ticket_count) OVER (PARTITION BY category_name ORDER BY month_start) AS previous_month_count
    FROM monthly_volume
),
increase_months AS (
    SELECT
        category_name,
        month_start,
        ticket_count,
        previous_month_count,
        ROW_NUMBER() OVER (PARTITION BY category_name ORDER BY month_start) AS rn
    FROM volume_with_lag
    WHERE previous_month_count IS NOT NULL
      AND ticket_count > previous_month_count
),
increase_streaks AS (
    SELECT
        category_name,
        month_start,
        ticket_count,
        previous_month_count,
        month_start - (rn::int * INTERVAL '1 month') AS streak_group
    FROM increase_months
)
SELECT
    category_name,
    MIN(month_start) AS increase_start,
    MAX(month_start) AS increase_end,
    COUNT(*) AS consecutive_increase_months,
    MIN(previous_month_count) AS starting_month_volume,
    MAX(ticket_count) AS ending_month_volume
FROM increase_streaks
GROUP BY category_name, streak_group
HAVING COUNT(*) >= 3
ORDER BY consecutive_increase_months DESC, ending_month_volume DESC;


-- 9. Escalation impact and fastest escalation paths.
WITH escalated_ticket_metrics AS (
    SELECT
        t.ticket_id,
        from_agent.team AS from_team,
        to_agent.team AS to_team,
        EXTRACT(EPOCH FROM (e.escalated_at - t.created_at)) / 3600 AS hours_before_escalation,
        EXTRACT(EPOCH FROM (t.resolved_at - e.escalated_at)) / 3600 AS hours_after_escalation,
        EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 3600 AS total_resolution_hours
    FROM escalations AS e
    JOIN tickets AS t
        ON e.ticket_id = t.ticket_id
    JOIN agents AS from_agent
        ON e.escalated_from_agent_id = from_agent.agent_id
    JOIN agents AS to_agent
        ON e.escalated_to_agent_id = to_agent.agent_id
    WHERE t.resolved_at IS NOT NULL
)
SELECT
    from_team || ' -> ' || to_team AS escalation_path,
    COUNT(*) AS escalated_tickets,
    ROUND(AVG(hours_before_escalation), 2) AS avg_hours_before_escalation,
    ROUND(AVG(hours_after_escalation), 2) AS avg_additional_hours_after_escalation,
    ROUND(AVG(total_resolution_hours), 2) AS avg_total_resolution_hours
FROM escalated_ticket_metrics
GROUP BY escalation_path
ORDER BY avg_total_resolution_hours;


-- 10. Problem-category report.
WITH category_metrics AS (
    SELECT
        c.category_name,
        COUNT(*) AS total_volume,
        COUNT(e.ticket_id) AS escalated_tickets,
        AVG(EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 3600) FILTER (WHERE t.resolved_at IS NOT NULL) AS avg_resolution_hours,
        COUNT(*) FILTER (
            WHERE t.resolved_at IS NOT NULL
              AND EXTRACT(EPOCH FROM (t.resolved_at - t.created_at)) / 60 > s.resolution_target_minutes
        ) * 100.0 / NULLIF(COUNT(*) FILTER (WHERE t.resolved_at IS NOT NULL), 0) AS sla_breach_rate_pct
    FROM tickets AS t
    JOIN categories AS c
        ON t.category_id = c.category_id
    JOIN sla_rules AS s
        ON t.priority = s.priority
    LEFT JOIN escalations AS e
        ON t.ticket_id = e.ticket_id
    GROUP BY c.category_name
),
monthly_volume AS (
    SELECT
        c.category_name,
        DATE_TRUNC('month', t.created_at)::date AS month_start,
        COUNT(*) AS ticket_count
    FROM tickets AS t
    JOIN categories AS c
        ON t.category_id = c.category_id
    GROUP BY c.category_name, DATE_TRUNC('month', t.created_at)::date
),
trend AS (
    SELECT
        category_name,
        MAX(ticket_count) FILTER (WHERE month_start = DATE '2026-05-01')
            - MAX(ticket_count) FILTER (WHERE month_start = DATE '2025-12-01') AS volume_change_dec_to_may
    FROM monthly_volume
    GROUP BY category_name
)
SELECT
    cm.category_name,
    cm.total_volume,
    ROUND(cm.sla_breach_rate_pct, 2) AS sla_breach_rate_pct,
    ROUND(cm.avg_resolution_hours, 2) AS avg_resolution_hours,
    ROUND(cm.escalated_tickets * 100.0 / cm.total_volume, 2) AS escalation_rate_pct,
    t.volume_change_dec_to_may,
    CASE
        WHEN cm.total_volume >= 900 AND t.volume_change_dec_to_may > 0 THEN 'High-volume and worsening'
        WHEN t.volume_change_dec_to_may > 0 THEN 'Worsening'
        ELSE 'Stable or improving'
    END AS category_flag
FROM category_metrics AS cm
JOIN trend AS t
    ON cm.category_name = t.category_name
ORDER BY
    CASE
        WHEN cm.total_volume >= 900 AND t.volume_change_dec_to_may > 0 THEN 1
        WHEN t.volume_change_dec_to_may > 0 THEN 2
        ELSE 3
    END,
    cm.total_volume DESC;
