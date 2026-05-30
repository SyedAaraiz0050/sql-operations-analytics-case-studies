"""Generate synthetic telecom churn seed data for PostgreSQL.

This script creates the file:

    case_study_01_telecom_churn/seed_data.sql

That generated SQL file contains INSERT statements for the telecom churn case
study. You run the generated SQL in DBeaver after running schema.sql.

Important beginner idea:
    This Python file does not create tables. The schema.sql file creates tables.
    This Python file only writes fake-but-realistic rows that can be inserted
    into those tables.
"""

from __future__ import annotations

import calendar
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


# A random seed makes the fake data repeatable.
#
# Without this, every run would produce different subscribers, churn dates, and
# billing patterns. With the seed, "random" choices happen the same way each
# time, which is useful for portfolio work and debugging.
RANDOM_SEED = 20260530

# The brief asks for about 5,000 subscribers.
SUBSCRIBER_COUNT = 5_000

# Path(__file__) means "the path to this Python script".
# .resolve() makes it an absolute path.
# .parents[1] goes up two levels:
#   scripts/generate_telecom_data.py -> scripts -> project root
# Then we append the case study folder and output filename.
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "case_study_01_telecom_churn" / "seed_data.sql"


# The dataset covers 12 months of activity: June 2025 through May 2026.
# Each value is the first day of the month so it can represent a billing month
# or usage month cleanly in SQL.
START_MONTH = date(2025, 6, 1)
END_MONTH = date(2026, 5, 1)
MONTHS = [
    date(2025, 6, 1),
    date(2025, 7, 1),
    date(2025, 8, 1),
    date(2025, 9, 1),
    date(2025, 10, 1),
    date(2025, 11, 1),
    date(2025, 12, 1),
    date(2026, 1, 1),
    date(2026, 2, 1),
    date(2026, 3, 1),
    date(2026, 4, 1),
    date(2026, 5, 1),
]


# These lists are small lookup pools. We randomly choose from them when creating
# subscribers. The names are fictional; the cities are real Newfoundland and
# Labrador cities from the project brief.
FIRST_NAMES = [
    "Aiden", "Ava", "Ben", "Brooke", "Caleb", "Charlotte", "Daniel", "Emma",
    "Ethan", "Grace", "Hannah", "Isaac", "Jack", "Julia", "Liam", "Maya",
    "Noah", "Olivia", "Owen", "Rachel", "Ryan", "Sarah", "Sophie", "Tyler",
    "Zachary", "Nadia", "Amir", "Leah", "Mason", "Chloe",
]
LAST_NAMES = [
    "Anderson", "Bennett", "Brown", "Clarke", "Collins", "Dawe", "Doyle",
    "Fitzgerald", "Flynn", "George", "Green", "Harris", "Hickey", "Johnson",
    "Kelly", "King", "Martin", "Miller", "Murphy", "O'Brien", "Parsons",
    "Power", "Reid", "Ryan", "Smith", "Taylor", "Walsh", "White", "Young",
]
CITIES = [
    "St. John's", "Mount Pearl", "Corner Brook", "Conception Bay South",
    "Paradise", "Grand Falls-Windsor", "Gander", "Clarenville",
]
SUPPORT_CATEGORIES = [
    "billing dispute",
    "technical issue",
    "plan inquiry",
    "cancellation request",
]


# Plans are stored as tuples:
#   (plan_id, plan_name, monthly_price, data_limit_gb, talk_minutes, text_limit)
#
# These rows go directly into the plans table.
PLANS = [
    (1, "Basic", 45.00, 10.00, 500, 1000),
    (2, "Plus", 65.00, 25.00, 1000, 2500),
    (3, "Premium", 85.00, 60.00, 2500, 5000),
    (4, "Business", 120.00, 120.00, 5000, 10000),
]

# This dictionary lets us quickly look up a plan by plan_id.
#
# Example:
#   PLAN_BY_ID[1]
# returns:
#   (1, "Basic", 45.00, 10.00, 500, 1000)
PLAN_BY_ID = {plan[0]: plan for plan in PLANS}


@dataclass
class SubscriberProfile:
    """A temporary Python-only object that stores one subscriber's traits.

    A dataclass is a convenient way to group related values together without
    writing a full custom class by hand.

    This object is not a database table. It exists only while the script runs.
    Later, values from this object are converted into rows for the subscribers,
    billing, usage_records, plan_changes, and support_interactions tables.
    """

    subscriber_id: int
    first_name: str
    last_name: str
    email: str
    phone: str
    plan_id: int
    signup_date: date
    status: str
    churn_date: date | None
    city: str

    # These three fields are hidden behavior drivers. They help make the data
    # realistic by influencing churn, bills, usage, and support history.
    support_count: int
    overuse_factor: float
    overdue_tendency: float

    # downgrade is either None or a tuple:
    #   (old_plan_id, new_plan_id, change_date)
    downgrade: tuple[int, int, date] | None


def sql_string(value: object) -> str:
    """Convert a Python value into a SQL-safe literal.

    Examples:
        None         -> NULL
        True         -> TRUE
        date object  -> '2026-05-30'
        "O'Brien"    -> 'O''Brien'

    SQL uses single quotes around text/date values. If the text itself contains
    a single quote, SQL escapes it by doubling the quote.
    """

    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, date):
        return f"'{value.isoformat()}'"
    return "'" + str(value).replace("'", "''") + "'"


def insert_statement(table: str, columns: list[str], rows: list[tuple[object, ...]]) -> str:
    """Build one multi-row INSERT statement.

    Instead of writing one INSERT per row, this creates SQL like:

        INSERT INTO plans (plan_id, plan_name) VALUES
        (1, 'Basic'),
        (2, 'Plus');

    Multi-row INSERTs keep the generated seed_data.sql file readable and faster
    to load than thousands of one-row INSERT statements.
    """

    values = []
    for row in rows:
        values.append("(" + ", ".join(sql_string(value) for value in row) + ")")
    return f"INSERT INTO {table} ({', '.join(columns)}) VALUES\n" + ",\n".join(values) + ";\n"


def month_floor(day: date) -> date:
    """Return the first day of the month for any date.

    Example:
        2026-05-30 -> 2026-05-01

    We use this because billing and usage records are monthly. The exact day of
    signup/churn matters for subscribers, but monthly tables should use a clean
    month value.
    """

    return date(day.year, day.month, 1)


def random_day_in_month(month: date) -> date:
    """Pick a random calendar day inside a given month."""

    last_day = calendar.monthrange(month.year, month.month)[1]
    return date(month.year, month.month, random.randint(1, last_day))


def random_day_between(start_day: date, end_day: date) -> date:
    """Pick a random date between two dates, including both endpoints."""

    span = (end_day - start_day).days
    return start_day + timedelta(days=random.randint(0, max(0, span)))


def weighted_choice(options: list[tuple[object, float]]) -> object:
    """Pick one value from a list where some values are more likely than others.

    The input looks like this:

        [("Basic", 0.42), ("Plus", 0.30), ("Premium", 0.20)]

    The numbers are weights, not exact percentages. A bigger weight means that
    option is more likely to be picked.
    """

    total = sum(weight for _, weight in options)
    pick = random.uniform(0, total)
    current = 0.0

    for value, weight in options:
        current += weight
        if pick <= current:
            return value

    # This fallback should almost never be used, but it protects against tiny
    # floating-point rounding issues.
    return options[-1][0]


def generate_profiles() -> list[SubscriberProfile]:
    """Create the subscriber-level data model.

    This is the heart of the realism logic.

    The script first creates 5,000 profiles. Each profile gets:
        - a fictional name, email, and phone number
        - a city
        - a current plan
        - a signup date
        - behavior traits such as support usage and overdue tendency

    Then each profile receives a churn-risk score. The score is higher when the
    subscriber matches the project brief's churn patterns:
        - Basic-tier customers churn more often
        - newer customers churn more often
        - subscribers with 3+ support contacts churn more often
        - data overuse correlates with churn
        - overdue payments correlate with churn
        - downgrades are often followed by churn

    Finally, the highest-scoring 835 subscribers are marked churned. That gives
    an overall churn rate of 16.7%, which sits inside the requested 15-18% range.
    """

    profiles: list[SubscriberProfile] = []

    # churn_candidates stores pairs:
    #   (churn_score, SubscriberProfile)
    #
    # We calculate scores first, then sort by score to decide who churns.
    churn_candidates: list[tuple[float, SubscriberProfile]] = []

    for subscriber_id in range(1, SUBSCRIBER_COUNT + 1):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)

        # The email needs to be unique. Adding subscriber_id guarantees that.
        clean_last = last_name.lower().replace("'", "").replace(" ", "")
        email = f"{first_name.lower()}.{clean_last}{subscriber_id}@example.com"

        # 709 is Newfoundland and Labrador's area code. These are fake numbers.
        phone = f"709-555-{subscriber_id:04d}"

        # More customers are on Basic/Plus than Business. That is a realistic
        # consumer telecom distribution.
        plan_id = weighted_choice([(1, 0.42), (2, 0.30), (3, 0.20), (4, 0.08)])

        # Signup dates range from 2023-01-01 through roughly 2026-05.
        # Some customers are long-tenured; others are new.
        signup_date = date(2023, 1, 1) + timedelta(days=random.randint(0, 1_240))

        city = weighted_choice([
            ("St. John's", 0.36),
            ("Mount Pearl", 0.14),
            ("Corner Brook", 0.13),
            ("Conception Bay South", 0.12),
            ("Paradise", 0.10),
            ("Grand Falls-Windsor", 0.06),
            ("Gander", 0.05),
            ("Clarenville", 0.04),
        ])

        # expovariate creates a right-skewed distribution:
        # most subscribers have few support contacts, while a small group has
        # many contacts. That shape is common in customer support data.
        support_count = max(0, int(random.expovariate(1 / 1.3)))
        if random.random() < 0.13:
            support_count += random.randint(2, 5)

        # lognormvariate is useful for usage data because usage cannot be
        # negative and some subscribers use much more data than average.
        overuse_factor = random.lognormvariate(-0.08, 0.36)

        # betavariate returns values between 0 and 1. Most values here are low,
        # but some subscribers get a higher tendency to pay late.
        overdue_tendency = random.betavariate(1.4, 8.0)

        # Some subscribers downgrade. The brief says downgrades should often be
        # followed by churn, so downgrade later increases the churn score.
        downgrade = None
        if plan_id > 1 and random.random() < 0.13:
            new_plan_id = plan_id - 1
            change_month = random.choice(MONTHS[1:9])
            downgrade = (plan_id, new_plan_id, random_day_in_month(change_month))

        tenure_months = max(1, (END_MONTH.year - signup_date.year) * 12 + END_MONTH.month - signup_date.month)

        # Churn score is not a real machine learning model. It is a transparent
        # rule-based score that encodes the business realism rules from the
        # project brief.
        score = 0.05
        score += 0.07 if plan_id == 1 else 0.01
        score += 0.07 if tenure_months < 6 else 0.02 if tenure_months < 12 else 0.0
        score += 0.09 if support_count >= 3 else 0.02 if support_count == 2 else 0.0
        score += 0.07 if overuse_factor > 1.15 else 0.0
        score += 0.05 if overdue_tendency > 0.25 else 0.0
        score += 0.16 if downgrade else 0.0

        # A small random nudge keeps the data from being too perfectly patterned.
        score += random.uniform(-0.025, 0.025)

        profile = SubscriberProfile(
            subscriber_id=subscriber_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            plan_id=plan_id if downgrade is None else downgrade[1],
            signup_date=signup_date,
            status="active",
            churn_date=None,
            city=city,
            support_count=support_count,
            overuse_factor=overuse_factor,
            overdue_tendency=overdue_tendency,
            downgrade=downgrade,
        )

        churn_candidates.append((score, profile))
        profiles.append(profile)

    # 835 / 5000 = 16.7% churn.
    target_churn = 835

    # Sort by churn score from highest to lowest. The [:target_churn] slice
    # keeps only the highest-risk profiles.
    for _, profile in sorted(churn_candidates, key=lambda item: item[0], reverse=True)[:target_churn]:
        earliest_month = max(month_floor(profile.signup_date), START_MONTH)

        # If the customer downgraded, churn should happen after the downgrade,
        # usually within a 20-90 day window.
        if profile.downgrade:
            old_plan_id, new_plan_id, change_date = profile.downgrade
            earliest_month = max(earliest_month, month_floor(change_date + timedelta(days=random.randint(20, 90))))

        possible_months = [month for month in MONTHS if month >= earliest_month]
        churn_month = random.choice(possible_months) if possible_months else END_MONTH
        profile.status = "churned"

        # Make sure churn_date is not before signup_date.
        month_end = date(
            churn_month.year,
            churn_month.month,
            calendar.monthrange(churn_month.year, churn_month.month)[1],
        )
        profile.churn_date = random_day_between(max(profile.signup_date, churn_month), month_end)

    # A small number of non-churned subscribers are suspended. This makes the
    # status field more realistic than just active/churned.
    active_profiles = [profile for profile in profiles if profile.status == "active"]
    for profile in random.sample(active_profiles, 125):
        profile.status = "suspended"

    return profiles


def plan_for_month(profile: SubscriberProfile, month: date) -> int:
    """Return which plan a subscriber had during a specific month.

    This matters for billing and usage. If a subscriber downgraded in October,
    months before October use the old plan and months after October use the new
    plan.
    """

    if profile.downgrade and month < month_floor(profile.downgrade[2]):
        return profile.downgrade[0]
    return profile.plan_id


def active_months(profile: SubscriberProfile) -> list[date]:
    """Return the months where a subscriber should have usage and billing rows.

    A subscriber should only have records after signing up. If they churned,
    they should not keep generating records after their churn month.
    """

    first_month = max(month_floor(profile.signup_date), START_MONTH)
    last_month = END_MONTH
    if profile.churn_date:
        last_month = min(month_floor(profile.churn_date), END_MONTH)
    return [month for month in MONTHS if first_month <= month <= last_month]


def generate_seed_sql() -> str:
    """Build the full contents of seed_data.sql as one large string."""

    # Set the seed before generating anything random.
    random.seed(RANDOM_SEED)

    # First create the subscriber profiles because all other tables depend on
    # subscribers existing.
    profiles = generate_profiles()

    # sections is a list of SQL text chunks. At the end, the chunks are joined
    # together into one big seed_data.sql file.
    sections: list[str] = [
        "-- Synthetic telecom churn seed data\n",
        "-- Generated by scripts/generate_telecom_data.py\n",
        "BEGIN;\n",
        "TRUNCATE TABLE support_interactions, plan_changes, billing, usage_records, subscribers, plans RESTART IDENTITY CASCADE;\n",
    ]

    # Insert plans first because subscribers reference plans through plan_id.
    sections.append(insert_statement(
        "plans",
        ["plan_id", "plan_name", "monthly_price", "data_limit_gb", "talk_minutes", "text_limit"],
        PLANS,
    ))

    # Convert SubscriberProfile objects into plain tuples that match the
    # subscribers table column order.
    subscriber_rows = [
        (
            profile.subscriber_id,
            profile.first_name,
            profile.last_name,
            profile.email,
            profile.phone,
            profile.plan_id,
            profile.signup_date,
            profile.status,
            profile.churn_date,
            profile.city,
            "NL",
        )
        for profile in profiles
    ]
    sections.append(insert_statement(
        "subscribers",
        ["subscriber_id", "first_name", "last_name", "email", "phone", "plan_id", "signup_date", "status", "churn_date", "city", "province"],
        subscriber_rows,
    ))

    # These lists collect rows for each child table before turning them into SQL.
    usage_rows: list[tuple[object, ...]] = []
    billing_rows: list[tuple[object, ...]] = []
    plan_change_rows: list[tuple[object, ...]] = []
    support_rows: list[tuple[object, ...]] = []

    # We manually assign IDs so the generated seed file is stable and easy to
    # inspect. PostgreSQL could auto-generate them, but explicit IDs make the
    # seed data easier to reason about.
    usage_id = 1
    billing_id = 1
    change_id = 1
    interaction_id = 1

    for profile in profiles:
        months = active_months(profile)

        # Generate plan-change records. Downgrades come from the profile realism
        # model. Upgrades are added occasionally so the plan_changes table is not
        # only downgrade events.
        if profile.downgrade:
            old_plan_id, new_plan_id, change_date = profile.downgrade
            plan_change_rows.append((change_id, profile.subscriber_id, old_plan_id, new_plan_id, change_date, "downgrade"))
            change_id += 1
        elif profile.plan_id < 4 and random.random() < 0.08:
            old_plan_id = profile.plan_id
            new_plan_id = profile.plan_id + 1
            change_date = random_day_in_month(random.choice(MONTHS[2:10]))
            plan_change_rows.append((change_id, profile.subscriber_id, old_plan_id, new_plan_id, change_date, "upgrade"))
            change_id += 1

        # Generate one usage row and one billing row for each active month.
        for month in months:
            plan_id = plan_for_month(profile, month)
            _, _, monthly_price, data_limit_gb, talk_minutes, text_limit = PLAN_BY_ID[plan_id]

            # Usage is based on the subscriber's plan limits and personal
            # overuse_factor. A higher overuse_factor means they are more likely
            # to exceed their data limit.
            data_used = max(0.2, random.gauss(data_limit_gb * profile.overuse_factor, data_limit_gb * 0.18))
            minutes_used = max(5, int(random.gauss(talk_minutes * random.uniform(0.45, 0.82), talk_minutes * 0.12)))
            texts_sent = max(0, int(random.gauss(text_limit * random.uniform(0.25, 0.72), text_limit * 0.10)))
            usage_rows.append((usage_id, profile.subscriber_id, month, round(data_used, 2), minutes_used, texts_sent))
            usage_id += 1

            # Billing starts with the monthly plan price. If data usage exceeds
            # the plan limit, an overage fee is added.
            overage_fee = max(0.0, data_used - data_limit_gb) * 6.0
            amount_billed = round(monthly_price + overage_fee, 2)

            # Churned subscribers get a higher overdue chance. This makes
            # overdue_flag correlate with churn, as requested in the brief.
            overdue = random.random() < min(0.65, profile.overdue_tendency + (0.12 if profile.status == "churned" else 0.0))

            # Some overdue bills are unpaid. Others are paid late or partially.
            if overdue and random.random() < 0.42:
                amount_paid = 0.00
                payment_date = None
            else:
                amount_paid = amount_billed if random.random() > 0.07 else round(amount_billed * random.uniform(0.35, 0.90), 2)
                payment_delay = random.randint(1, 18 if not overdue else 45)
                payment_date = random_day_in_month(month) + timedelta(days=payment_delay)

            billing_rows.append((billing_id, profile.subscriber_id, month, amount_billed, amount_paid, payment_date, overdue))
            billing_id += 1

        # Generate support interactions after monthly records. Subscribers with
        # higher support_count get more rows here, and churned subscribers are
        # more likely to have cancellation requests.
        for _ in range(profile.support_count):
            if not months:
                continue

            interaction_month = random.choice(months)
            category = weighted_choice([
                ("billing dispute", 0.28 + profile.overdue_tendency),
                ("technical issue", 0.34),
                ("plan inquiry", 0.25),
                ("cancellation request", 0.07 + (0.18 if profile.status == "churned" else 0.0)),
            ])
            interaction_date = random_day_in_month(interaction_month)

            # Cancellation requests are less likely to be marked resolved.
            resolved = random.random() > (0.10 if category != "cancellation request" else 0.25)
            support_rows.append((interaction_id, profile.subscriber_id, interaction_date, category, resolved))
            interaction_id += 1

    # Large INSERT statements can become unwieldy, so child-table rows are split
    # into batches of 5,000 rows per INSERT.
    batch_size = 5_000
    for table, columns, rows in [
        ("usage_records", ["usage_id", "subscriber_id", "usage_month", "data_used_gb", "minutes_used", "texts_sent"], usage_rows),
        ("billing", ["billing_id", "subscriber_id", "billing_month", "amount_billed", "amount_paid", "payment_date", "overdue_flag"], billing_rows),
        ("plan_changes", ["change_id", "subscriber_id", "old_plan_id", "new_plan_id", "change_date", "change_type"], plan_change_rows),
        ("support_interactions", ["interaction_id", "subscriber_id", "interaction_date", "category", "resolved"], support_rows),
    ]:
        for start in range(0, len(rows), batch_size):
            sections.append(insert_statement(table, columns, rows[start:start + batch_size]))

    sections.append("COMMIT;\n")
    return "\n".join(sections)


def main() -> None:
    """Script entry point.

    When you run:

        python scripts/generate_telecom_data.py

    Python calls this function, writes seed_data.sql, and prints the output path.
    """

    OUTPUT_PATH.write_text(generate_seed_sql(), encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")


# This is a common Python pattern.
#
# It means:
#   If this file is run directly, call main().
#   If this file is imported by another Python file, do not call main()
#   automatically.
if __name__ == "__main__":
    main()
