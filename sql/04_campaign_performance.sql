WITH campaign_stats AS (
    SELECT
        c.campaign_id,
        c.campaign_name,
        c.channel,
        c.spend,
        c.impressions,
        c.clicks,
        c.conversions,
        c.attributed_revenue,
        COALESCE(SUM(o.net_revenue), 0) AS tracked_order_revenue,
        COALESCE(COUNT(o.order_id), 0) AS tracked_orders
    FROM campaigns c
    LEFT JOIN orders o ON c.campaign_id = o.campaign_id
    GROUP BY 1, 2, 3, 4, 5, 6, 7, 8
),
ranked AS (
    SELECT
        *,
        CASE WHEN clicks > 0 THEN 1.0 * conversions / clicks ELSE 0 END AS click_to_conversion,
        CASE WHEN spend > 0 THEN (attributed_revenue - spend) / spend ELSE 0 END AS roi_proxy,
        CASE WHEN conversions > 0 THEN spend / conversions ELSE NULL END AS cac_proxy,
        RANK() OVER (PARTITION BY channel ORDER BY attributed_revenue DESC) AS channel_rank
    FROM campaign_stats
)
SELECT
    campaign_id,
    campaign_name,
    channel,
    ROUND(spend, 2) AS spend,
    impressions,
    clicks,
    conversions,
    ROUND(attributed_revenue, 2) AS attributed_revenue,
    tracked_orders,
    ROUND(tracked_order_revenue, 2) AS tracked_order_revenue,
    ROUND(click_to_conversion, 4) AS click_to_conversion,
    ROUND(roi_proxy, 4) AS roi_proxy,
    ROUND(cac_proxy, 2) AS cac_proxy,
    channel_rank
FROM ranked
ORDER BY roi_proxy DESC;
