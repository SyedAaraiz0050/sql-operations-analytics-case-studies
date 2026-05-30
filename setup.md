# Setup

## Requirements

- PostgreSQL
- DBeaver or another SQL client
- Python 3.10+ only if you want to regenerate seed data

## Local Database

Create one PostgreSQL database for both case studies:

```sql
CREATE DATABASE sql_operations_analytics;
```

Recommended local connection settings:

```text
Host: localhost
Port: 5432
Database: sql_operations_analytics
Username: postgres
Password: password
```

## Load Telecom Churn Data

Run these files in DBeaver, in order:

```text
case_study_01_telecom_churn/schema.sql
case_study_01_telecom_churn/seed_data.sql
```

Expected row counts:

| Table | Rows |
|---|---:|
| plans | 4 |
| subscribers | 5,000 |
| usage_records | 49,645 |
| billing | 49,645 |
| plan_changes | 718 |
| support_interactions | 6,518 |

## Load Application Support Data

Run these files in DBeaver, in order:

```text
case_study_02_application_support/schema.sql
case_study_02_application_support/seed_data.sql
```

Expected row counts:

| Table | Rows |
|---|---:|
| agents | 15 |
| categories | 8 |
| sla_rules | 4 |
| tickets | 8,000 |
| escalations | 402 |

## Regenerate Seed Data

The generated `seed_data.sql` files are already committed. Regeneration is optional.

```bash
python scripts/generate_telecom_data.py
python scripts/generate_ticket_data.py
```

After regenerating, rerun the matching schema and seed files in DBeaver.

## Run The Case Studies

Open and run:

```text
case_study_01_telecom_churn/solutions.sql
case_study_02_application_support/solutions.sql
```

Each query is commented so the business question, SQL logic, and analytical technique are easier to explain in an interview.
