
-- ============================================================
-- ZIPPTO NIGHT OWL - SQL BUSINESS ANALYSIS
-- 12 BUSINESS QUESTIONS
-- Matches Python business analysis logic
-- ============================================================

-- DATA VIEWS

CREATE OR REPLACE VIEW orders AS
SELECT *
FROM read_csv_auto(
    'data/processed/orders_clean.csv',
    header = true
);

CREATE OR REPLACE VIEW financials AS
SELECT *
FROM read_csv_auto(
    'data/processed/order_financials.csv',
    header = true
);

CREATE OR REPLACE VIEW experiment AS
SELECT *
FROM read_csv_auto(
    'data/raw/experiment_assignment.csv',
    header = true
);

CREATE OR REPLACE VIEW raw_orders AS
SELECT *
FROM read_csv_auto(
    'data/raw/orders.csv',
    header = true,
    all_varchar = true
);

-- Q1: Total delivered orders - all 16 weeks

SELECT
    COUNT(*) AS delivered_orders
FROM orders
WHERE status = 'DELIVERED';

-- Q2: Net GMV by city since launch
-- Net GMV = delivered GMV + negative refund GMV
-- Refunds are attributed to original delivered order city.

WITH delivered_since AS (
    SELECT
        city,
        SUM(gmv) AS delivered_gmv
    FROM orders
    WHERE status = 'DELIVERED'
      AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
    GROUP BY city
),
refund_matches AS (
    SELECT
        r.gmv AS refund_gmv,
        o.city AS original_city
    FROM orders r
    JOIN orders o
      ON o.order_id = LEFT(r.order_id, LENGTH(r.order_id) - 2)
    WHERE r.status = 'REFUNDED'
      AND o.status = 'DELIVERED'
      AND CAST(o.created_at_IST AS DATE) >= DATE '2026-09-28'
),
refund_by_city AS (
    SELECT
        original_city AS city,
        SUM(refund_gmv) AS refund_gmv
    FROM refund_matches
    GROUP BY original_city
)
SELECT
    d.city,
    ROUND(
        d.delivered_gmv + COALESCE(r.refund_gmv, 0),
        2
    ) AS net_gmv_inr
FROM delivered_since d
LEFT JOIN refund_by_city r
  ON d.city = r.city
ORDER BY net_gmv_inr DESC;

-- Q3: Night order share since launch

SELECT
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_night = TRUE)
        / NULLIF(COUNT(*), 0),
        2
    ) AS night_order_share_pct
FROM orders
WHERE status = 'DELIVERED'
  AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28';

-- Q4: Night versus day average order value

SELECT
    CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS period,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE status = 'DELIVERED'
  AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
GROUP BY is_night
ORDER BY is_night DESC;

-- Q5: Night versus day on-time delivery

SELECT
    CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS period,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_delivery_pct
FROM orders
WHERE status = 'DELIVERED'
  AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
GROUP BY is_night
ORDER BY is_night DESC;

-- Q6: Contribution margin per order

SELECT
    CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS period,
    ROUND(AVG(contribution_margin), 2)
        AS contribution_margin_per_order
FROM financials
WHERE status = 'DELIVERED'
  AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
GROUP BY is_night
ORDER BY is_night DESC;

-- Q7: Worst performing city by night contribution margin

SELECT
    city,
    ROUND(AVG(contribution_margin), 2)
        AS night_contribution_margin_per_order
FROM financials
WHERE status = 'DELIVERED'
  AND is_night = TRUE
  AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
GROUP BY city
ORDER BY night_contribution_margin_per_order ASC
LIMIT 1;

-- Q8: Night repeat customer rate

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_night = TRUE
      AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    COUNT(*) FILTER (WHERE night_orders > 1) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE night_orders > 1)
        / NULLIF(COUNT(*), 0),
        2
    ) AS night_repeat_rate_pct
FROM customer_orders;

-- Q9: Refund rate - night versus day

WITH delivered_sales AS (
    SELECT
        CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS period,
        SUM(gmv) AS delivered_gmv
    FROM orders
    WHERE status = 'DELIVERED'
      AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
    GROUP BY is_night
),
refund_sales AS (
    SELECT
        CASE WHEN o.is_night THEN 'Night' ELSE 'Day' END AS period,
        -SUM(r.gmv) AS refunded_gmv
    FROM orders r
    JOIN orders o
      ON o.order_id = LEFT(r.order_id, LENGTH(r.order_id) - 2)
    WHERE r.status = 'REFUNDED'
      AND o.status = 'DELIVERED'
      AND CAST(o.created_at_IST AS DATE) >= DATE '2026-09-28'
    GROUP BY o.is_night
)
SELECT
    d.period,
    ROUND(
        100.0 * COALESCE(r.refunded_gmv, 0)
        / NULLIF(d.delivered_gmv, 0),
        2
    ) AS refund_rate_pct
FROM delivered_sales d
LEFT JOIN refund_sales r
  ON d.period = r.period
ORDER BY d.period;

-- Q10: Duplicate rows in original raw dataset

SELECT
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows
FROM raw_orders;

-- Q11: Raw UTC timestamp rows

SELECT
    COUNT(*) AS utc_timestamp_rows
FROM raw_orders
WHERE RIGHT(TRIM(CAST(created_at AS VARCHAR)), 1) = 'Z';

-- Q12: Free delivery experiment - night orders per assigned user

WITH night_counts AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_night = TRUE
      AND CAST(created_at_IST AS DATE) >= DATE '2026-09-28'
    GROUP BY customer_id
),
experiment_results AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COALESCE(n.night_orders, 0) AS night_orders
    FROM experiment e
    LEFT JOIN night_counts n
      ON e.customer_id = n.customer_id
),
group_summary AS (
    SELECT
        experiment_group,
        AVG(night_orders) AS avg_night_orders,
        SUM(night_orders) AS total_night_orders,
        COUNT(*) AS assigned_users
    FROM experiment_results
    GROUP BY experiment_group
)
SELECT
    experiment_group,
    ROUND(avg_night_orders, 4) AS avg_night_orders_per_user,
    total_night_orders,
    assigned_users,
    ROUND(
        100.0 * (
            MAX(CASE
                WHEN experiment_group = 'free_delivery'
                THEN avg_night_orders
            END) OVER ()
            -
            MAX(CASE
                WHEN experiment_group = 'control'
                THEN avg_night_orders
            END) OVER ()
        )
        /
        NULLIF(
            MAX(CASE
                WHEN experiment_group = 'control'
                THEN avg_night_orders
            END) OVER (),
            0
        ),
        2
    ) AS relative_lift_pct
FROM group_summary
ORDER BY experiment_group;
