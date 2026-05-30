# SQL Operations Analytics Case Studies

This repository contains two end-to-end SQL case studies designed to demonstrate practical analytics work in operations-heavy business environments. Each case study includes a normalized PostgreSQL schema, realistic synthetic data, business questions, commented SQL solutions, business insights, and an entity relationship diagram.

The project is intentionally SQL-first. It is built so a reviewer can load the data, run the queries, inspect the outputs, and see how business questions are translated into reliable SQL analysis.

## Case Studies

| Case study | Business problem | Primary audience |
|---|---|---|
| Telecom Subscriber Churn Analysis | Identify churn patterns, revenue drivers, customer risk signals, and retention opportunities for a wireless telecom provider. | Data Analyst, BI Analyst, Telecom Analyst, Sales Operations Analyst |
| Application Support Ticket Analytics | Analyze service desk workload, SLA performance, agent throughput, escalation patterns, and recurring operational issues. | Application Support Analyst, Technical Analyst, Service Desk Analyst, Operations Analyst |

## What This Project Demonstrates

- Designing relational schemas with primary keys, foreign keys, constraints, and indexes.
- Creating realistic synthetic operational data that preserves business patterns without using proprietary data.
- Writing SQL that answers business questions clearly and reproducibly.
- Using joins, aggregation, date logic, CTEs, window functions, conditional aggregation, and risk scoring.
- Interpreting query outputs in plain English for business stakeholders.

## Repository Structure

```text
case_study_01_telecom_churn/
  schema.sql
  seed_data.sql
  questions.md
  solutions.sql
  insights.md

case_study_02_application_support/
  schema.sql
  seed_data.sql
  questions.md
  solutions.sql
  insights.md

scripts/
  generate_telecom_data.py
  generate_ticket_data.py

docs/
  erd_telecom_churn.png
  erd_application_support.png

setup.md
README.md
requirements.txt
```

## Case Study 1: Telecom Subscriber Churn Analysis

A wireless telecom provider wants to understand why subscribers leave and which active subscribers are most at risk. The schema models subscribers, plans, monthly usage, billing, plan changes, and support interactions.

The analysis answers questions such as:

- What is the current active, churned, and suspended subscriber mix?
- Which plan tiers generate the most revenue?
- How does churn vary by month, plan tier, tenure cohort, and city?
- Which subscribers repeatedly exceed their data limits?
- Are downgrades followed by churn?
- Which active subscribers should be prioritized for retention outreach?

Key outputs from the generated dataset:

- 5,000 subscribers.
- 16.70% overall churn rate.
- Basic tier has the highest churn rate.
- Downgraded subscribers have materially higher 90-day churn than the baseline.
- A churn-risk query identifies the top active subscribers for retention outreach.

## Case Study 2: Application Support Ticket Analytics

An IT service desk wants to understand ticket workload, SLA compliance, agent performance, and categories that may need process or engineering intervention. The schema models tickets, agents, categories, SLA rules, and escalations.

The analysis answers questions such as:

- How many tickets are open, in progress, resolved, and escalated?
- Which categories drive the most ticket volume?
- Which priority levels and categories breach SLAs most often?
- When does ticket volume peak by day and hour?
- Which agents handle the most volume and with what SLA performance?
- Which categories are worsening over time?
- Which escalation paths add the most resolution time?

Key outputs from the generated dataset:

- 8,000 tickets over a six-month period.
- Monday morning is the highest-volume staffing window.
- Password Reset and Access Request drive the most volume.
- Hardware Failure and Application Error have the slowest resolution times.
- Application Error and Network Connectivity are flagged as worsening problem categories.

## SQL Techniques Covered

| SQL technique | Telecom churn | Application support |
|---|---:|---:|
| `COUNT`, `SUM`, `AVG`, `MIN`, `MAX` | Yes | Yes |
| `GROUP BY` and `HAVING` | Yes | Yes |
| `INNER JOIN` and `LEFT JOIN` | Yes | Yes |
| `CASE WHEN` | Yes | Yes |
| Date and timestamp arithmetic | Yes | Yes |
| `DATE_TRUNC`, `EXTRACT`, `AGE` | Yes | Yes |
| Conditional aggregation with `FILTER` | Yes | Yes |
| CTEs with `WITH` | Yes | Yes |
| Window functions with `LAG` and `RANK` | Yes | Yes |
| Rolling averages | No | Yes |
| Cohort analysis | Yes | No |
| SLA breach analysis | No | Yes |
| Risk scoring and operational flags | Yes | Yes |

## Entity Relationship Diagrams

### Telecom Subscriber Churn

![Telecom Subscriber Churn ERD](docs/erd_telecom_churn.png)

### Application Support Ticket Analytics

![Application Support Ticket Analytics ERD](docs/erd_application_support.png)

## Quick Start

Create a PostgreSQL database:

```sql
CREATE DATABASE sql_operations_analytics;
```

Load the telecom case study:

```bash
psql -U postgres -d sql_operations_analytics -f case_study_01_telecom_churn/schema.sql
psql -U postgres -d sql_operations_analytics -f case_study_01_telecom_churn/seed_data.sql
```

Load the application support case study:

```bash
psql -U postgres -d sql_operations_analytics -f case_study_02_application_support/schema.sql
psql -U postgres -d sql_operations_analytics -f case_study_02_application_support/seed_data.sql
```

Then run:

```text
case_study_01_telecom_churn/solutions.sql
case_study_02_application_support/solutions.sql
```

See `setup.md` for detailed loading instructions and expected row counts.

## Data Notes

All data is synthetic. The seed data is generated to include realistic business patterns, such as higher churn among lower-tier telecom plans, repeated data overages, payment risk, Monday-heavy support volume, right-skewed resolution times, and category-specific SLA risk.

The Python generation scripts are included so the data generation logic can be reviewed and rerun, but the committed `seed_data.sql` files are the source files needed to load the project.
