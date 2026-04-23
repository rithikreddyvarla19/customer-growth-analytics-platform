# Data Dictionary

## customers
- `customer_id`: Unique customer identifier.
- `signup_date`: Date the customer first registered.
- `country`, `state`, `city`: Geography dimensions.
- `acquisition_channel`: Primary acquisition source (Paid Search, Organic, Social, etc.).
- `device_preference`: Dominant device for engagement.
- `age_group`: Customer age segment.

## subscriptions
- `subscription_id`: Unique subscription identifier.
- `customer_id`: Foreign key to customers.
- `plan_type`: Subscription plan tier.
- `start_date`, `end_date`: Subscription lifecycle dates.
- `status`: Active or Cancelled.
- `monthly_fee`: Monthly price proxy.
- `billing_cycle`: Monthly or Annual.
- `auto_renew`: Auto-renew status.
- `cancel_reason`: Stated cancellation reason when cancelled.

## orders
- `order_id`: Unique order identifier.
- `customer_id`: Foreign key to customers.
- `order_date`: Transaction date.
- `order_amount`: Gross transaction amount.
- `discount_amount`: Applied discount.
- `net_revenue`: Net realized revenue.
- `product_category`: Product family.
- `payment_method`: Checkout payment method.
- `campaign_id`: Associated campaign ID, or -1 when unattributed.
- `acquisition_channel`: Customer acquisition channel.
- `device_type`: Device used during purchase.

## campaigns
- `campaign_id`: Unique campaign identifier.
- `campaign_name`: Campaign label.
- `channel`: Marketing channel.
- `start_date`, `end_date`: Campaign flight dates.
- `spend`: Campaign spend.
- `target_segment`: Intended customer target group.
- `impressions`, `clicks`, `conversions`: Funnel counts.
- `attributed_revenue`: Revenue attribution proxy.

## web_events
- `event_id`: Unique event identifier.
- `customer_id`: Foreign key to customers.
- `event_ts`: Event timestamp.
- `event_name`: Web/app event type.
- `session_id`: Session identifier.
- `device_type`: Device for event session.
- `traffic_source`: Session source channel.
- `campaign_id`: Campaign association if present.
- `is_conversion_event`: Binary conversion marker.

## support_tickets
- `ticket_id`: Unique support ticket identifier.
- `customer_id`: Foreign key to customers.
- `created_at`, `resolved_at`: Ticket lifecycle timestamps.
- `issue_type`: Support category.
- `severity`: Ticket severity level.
- `channel`: Support contact channel.
- `satisfaction_score`: Post-resolution satisfaction score (1-5).
- `is_escalated`: Escalation indicator.
- `resolution_hours`: Ticket resolution duration.

## churn_signals
- `customer_id`: Foreign key to customers.
- `signal_date`: Snapshot date for churn indicators.
- `days_since_last_activity`: Recency metric.
- `payment_failures`: Recent failed payment count.
- `last_nps_score`: Most recent NPS-style sentiment score.
- `support_contacts_30d`: Support interactions in recent period.
- `risk_score`: Composite churn risk score (0-1).
- `churn_flag`: High-risk churn classification indicator.

## customer_360
- Denormalized analysis table blending customer profile, value metrics, subscription state, support profile, and churn risk indicators.
