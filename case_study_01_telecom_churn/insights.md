# Telecom Subscriber Churn Analysis Insights

## 1. Subscriber Status Mix

The subscriber base has 5,000 customers: 4,040 active subscribers, 835 churned subscribers, and 125 suspended subscribers. That puts overall churn at 16.70%, which is high enough to matter commercially but still realistic for a retention case study.

The suspended segment is small at 2.50%, so the primary business problem is not account suspension. The larger issue is voluntary customer loss, especially among segments with clear risk signals.

## 2. Revenue By Plan Tier

Premium generates the most billed revenue at $1.36M, narrowly ahead of Plus at $1.33M. Basic produces $1.17M, while Business contributes $807.9K despite having the highest average monthly bill.

This shows a useful portfolio-style business tension: the highest-priced plan is not automatically the biggest revenue driver. Premium and Plus matter most because they combine meaningful price points with larger subscriber volume.

## 3. Monthly Churn Rate

Monthly churn increases across the 12-month window. It starts at 0.48% in June 2025, rises above 2% in February 2026, and peaks at 4.93% in May 2026.

That pattern suggests churn pressure is building over time instead of staying flat. In a real business, this would justify a deeper investigation into recent pricing, service quality, competitive offers, or billing changes.

## 4. ARPU By Plan Tier And City

Business has the strongest ARPU segments, led by Mount Pearl at $2,823.91 and Grand Falls-Windsor at $2,565.79. Premium segments are consistently above Plus and Basic, with Premium in Conception Bay South reaching $1,539.55.

Basic ARPU is much lower, generally around $500-$540 across cities. This reinforces that plan tier is the main ARPU driver, while city differences matter more within each plan tier.

## 5. Consecutive Data Overages

2,031 subscribers exceeded their plan's data limit for at least 3 consecutive months. That is a large at-risk group because repeated overages can create bill shock and frustration.

This is a practical retention opportunity. Customers with repeated overages could be targeted with proactive plan-fit outreach, especially when the cost of an upgrade is lower than repeated overage fees.

## 6. Tenure Cohorts

The highest churn rate is in the 0-3 month cohort at 52.29%, followed by 4-6 months at 25.00%. Churn drops sharply after the first year: 13-24 month subscribers churn at 11.39%, and 25+ month subscribers churn at 9.56%.

The first six months are clearly the critical onboarding and retention window. A telecom team should prioritize early lifecycle interventions, such as first-bill education, plan-fit checks, and support follow-up after activation.

## 7. City Churn Ranking

Corner Brook has the highest churn rate at 19.05%, followed by St. John's at 17.96% and Grand Falls-Windsor at 17.13%. Gander is lowest at 11.20%.

The spread between the highest and lowest city is meaningful. A regional manager would want to compare network issues, store experience, competitor activity, and plan mix in Corner Brook versus lower-churn cities like Gander.

## 8. Declining Usage Streaks

1,205 subscribers show 3 or more consecutive months of declining data usage. Declining usage is a leading indicator because customers often disengage before they formally churn.

This group is not the same as the overage group. It represents a different retention motion: re-engagement, value reminders, or checking whether the customer has moved usage to another provider.

## 9. Downgrade-To-Churn Risk

388 subscribers downgraded their plan, and 23.71% churned within 90 days of the downgrade. That is 7.01 percentage points above the overall baseline churn rate of 16.70%.

Downgrades are therefore not just harmless cost optimization. They are a warning event that should trigger retention outreach, especially if combined with overdue payments or recent support interactions.

## 10. Churn Risk Flag

Among active subscribers, 324 are flagged High risk, 1,448 are Medium risk, and 2,268 are Low risk. The highest-risk subscribers combine multiple signals: overdue payments, unpaid balances, support friction, cancellation requests, over-limit usage, declining usage, and short tenure.

This query turns raw operational data into an actionable call list. A retention team could start with the top 50 High-risk accounts and personalize outreach based on each subscriber's visible risk factors.
