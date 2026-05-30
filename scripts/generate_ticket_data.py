"""Generate synthetic application support ticket seed data for PostgreSQL.

The generated file is:

    case_study_02_application_support/seed_data.sql

The script creates realistic operational support data:
    - higher ticket volume on Mondays
    - lower ticket volume on weekends
    - priority mix close to the project brief
    - fast categories such as Password Reset and Access Request
    - slower, breach-prone categories such as Hardware Failure and Application Error
    - Tier 1 agents handling the most volume and escalating some urgent tickets
"""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from pathlib import Path


RANDOM_SEED = 20260530
TICKET_COUNT = 8_000
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "case_study_02_application_support" / "seed_data.sql"

START_DATE = date(2025, 12, 1)
END_DATE = date(2026, 5, 31)

FIRST_NAMES = [
    "Aiden", "Ava", "Ben", "Brooke", "Caleb", "Charlotte", "Daniel", "Emma",
    "Ethan", "Grace", "Hannah", "Isaac", "Jack", "Julia", "Liam", "Maya",
    "Noah", "Olivia", "Owen", "Rachel", "Ryan", "Sarah", "Sophie", "Tyler",
]
LAST_NAMES = [
    "Anderson", "Bennett", "Brown", "Clarke", "Collins", "Dawe", "Doyle",
    "Fitzgerald", "Flynn", "George", "Green", "Harris", "Hickey", "Johnson",
    "Kelly", "King", "Martin", "Miller", "Murphy", "Parsons", "Power",
    "Reid", "Ryan", "Smith", "Taylor", "Walsh", "White", "Young",
]

CATEGORIES = [
    (1, "Password Reset"),
    (2, "VPN Issue"),
    (3, "Software Install"),
    (4, "Hardware Failure"),
    (5, "Access Request"),
    (6, "Email Issue"),
    (7, "Network Connectivity"),
    (8, "Application Error"),
]

SLA_RULES = [
    ("P1", 15, 60),
    ("P2", 30, 240),
    ("P3", 60, 480),
    ("P4", 120, 1440),
]

AGENTS = [
    (1, "Maya Bennett", "Tier 1", "morning", date(2023, 3, 6)),
    (2, "Noah Clarke", "Tier 1", "morning", date(2022, 8, 15)),
    (3, "Olivia Doyle", "Tier 1", "afternoon", date(2024, 1, 22)),
    (4, "Liam Fitzgerald", "Tier 1", "afternoon", date(2023, 11, 13)),
    (5, "Emma Harris", "Tier 1", "evening", date(2024, 5, 20)),
    (6, "Jack Kelly", "Tier 1", "evening", date(2022, 6, 27)),
    (7, "Ava Martin", "Tier 2", "morning", date(2021, 9, 7)),
    (8, "Ethan Murphy", "Tier 2", "morning", date(2020, 2, 10)),
    (9, "Grace Parsons", "Tier 2", "afternoon", date(2022, 4, 18)),
    (10, "Ryan Power", "Tier 2", "afternoon", date(2021, 12, 1)),
    (11, "Sarah Reid", "Tier 2", "evening", date(2023, 7, 24)),
    (12, "Tyler Walsh", "Tier 2", "evening", date(2020, 10, 5)),
    (13, "Charlotte Smith", "Tier 3", "morning", date(2019, 1, 14)),
    (14, "Daniel White", "Tier 3", "afternoon", date(2018, 6, 11)),
    (15, "Hannah Young", "Tier 3", "evening", date(2019, 9, 30)),
]

CATEGORY_WEIGHTS = [
    (1, 0.22),
    (2, 0.13),
    (3, 0.11),
    (4, 0.09),
    (5, 0.18),
    (6, 0.12),
    (7, 0.08),
    (8, 0.07),
]

PRIORITY_WEIGHTS = [
    ("P1", 0.05),
    ("P2", 0.15),
    ("P3", 0.50),
    ("P4", 0.30),
]

SLA_BY_PRIORITY = {priority: resolution for priority, _, resolution in SLA_RULES}
AGENT_BY_ID = {agent_id: (name, team, shift, hire_date) for agent_id, name, team, shift, hire_date in AGENTS}
CATEGORY_BY_ID = {category_id: name for category_id, name in CATEGORIES}


def sql_string(value: object) -> str:
    """Convert Python values into SQL literals."""

    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, datetime):
        return f"'{value.isoformat(sep=' ')}'"
    if isinstance(value, date):
        return f"'{value.isoformat()}'"
    return "'" + str(value).replace("'", "''") + "'"


def insert_statement(table: str, columns: list[str], rows: list[tuple[object, ...]]) -> str:
    """Return a multi-row INSERT statement for a table."""

    values = []
    for row in rows:
        values.append("(" + ", ".join(sql_string(value) for value in row) + ")")
    return f"INSERT INTO {table} ({', '.join(columns)}) VALUES\n" + ",\n".join(values) + ";\n"


def weighted_choice(options: list[tuple[object, float]]) -> object:
    """Choose a value where larger weights are more likely to be selected."""

    total = sum(weight for _, weight in options)
    pick = random.uniform(0, total)
    current = 0.0
    for value, weight in options:
        current += weight
        if pick <= current:
            return value
    return options[-1][0]


def random_created_at() -> datetime:
    """Create a realistic ticket timestamp.

    Mondays get extra weight and weekends get less weight. Business hours carry
    most volume, with some evening/off-hour tickets still present.
    """

    day_count = (END_DATE - START_DATE).days + 1
    while True:
        created_date = START_DATE + timedelta(days=random.randint(0, day_count - 1))
        weekday = created_date.weekday()
        day_weight = {0: 1.55, 1: 1.15, 2: 1.10, 3: 1.00, 4: 0.95, 5: 0.35, 6: 0.28}[weekday]
        if random.random() <= day_weight / 1.55:
            break

    hour = int(weighted_choice([
        (8, 0.08), (9, 0.12), (10, 0.12), (11, 0.10), (12, 0.08),
        (13, 0.10), (14, 0.11), (15, 0.10), (16, 0.08), (17, 0.05),
        (18, 0.03), (19, 0.02), (20, 0.01),
    ]))
    return datetime.combine(created_date, datetime.min.time()) + timedelta(
        hours=hour,
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59),
    )


def choose_agent(priority: str) -> int:
    """Assign most tickets to Tier 1, with more urgent work sometimes higher."""

    if priority in ("P1", "P2"):
        return int(weighted_choice([
            (1, 0.09), (2, 0.09), (3, 0.08), (4, 0.08), (5, 0.07), (6, 0.07),
            (7, 0.09), (8, 0.09), (9, 0.08), (10, 0.08), (11, 0.06), (12, 0.06),
            (13, 0.04), (14, 0.04), (15, 0.03),
        ]))
    return int(weighted_choice([
        (1, 0.12), (2, 0.12), (3, 0.11), (4, 0.11), (5, 0.10), (6, 0.10),
        (7, 0.06), (8, 0.06), (9, 0.05), (10, 0.05), (11, 0.04), (12, 0.04),
        (13, 0.02), (14, 0.01), (15, 0.01),
    ]))


def resolution_minutes(category_id: int, priority: str, was_escalated: bool) -> int:
    """Generate right-skewed resolution times.

    Most tickets resolve quickly, but a few take much longer. Hardware Failure
    and Application Error are intentionally slower and breach SLAs more often.
    """

    base_by_category = {
        1: 0.35,  # Password Reset
        2: 0.95,  # VPN Issue
        3: 0.90,  # Software Install
        4: 1.85,  # Hardware Failure
        5: 0.45,  # Access Request
        6: 0.85,  # Email Issue
        7: 1.25,  # Network Connectivity
        8: 1.90,  # Application Error
    }
    priority_factor = {"P1": 0.80, "P2": 0.95, "P3": 1.05, "P4": 1.15}[priority]
    target = SLA_BY_PRIORITY[priority]
    multiplier = random.lognormvariate(-0.25, 0.72) * base_by_category[category_id] * priority_factor
    if was_escalated:
        multiplier += random.uniform(0.25, 0.95)
    return max(5, int(target * multiplier))


def subject_for_category(category_id: int) -> str:
    """Return a simple ticket subject for the selected category."""

    category = CATEGORY_BY_ID[category_id]
    return {
        "Password Reset": "User cannot reset account password",
        "VPN Issue": "VPN connection fails after login",
        "Software Install": "Request to install approved desktop software",
        "Hardware Failure": "Laptop hardware issue requires support",
        "Access Request": "Access request for internal application",
        "Email Issue": "Mailbox delivery or sync issue",
        "Network Connectivity": "Intermittent network connectivity issue",
        "Application Error": "Business application error reported by user",
    }[category]


def generate_seed_sql() -> str:
    """Build the complete support seed SQL file."""

    random.seed(RANDOM_SEED)

    ticket_rows: list[tuple[object, ...]] = []
    escalation_rows: list[tuple[object, ...]] = []
    escalation_id = 1

    for ticket_id in range(1, TICKET_COUNT + 1):
        created_at = random_created_at()

        # Application Error and Network Connectivity trend upward over time so
        # the later analytical query can identify worsening categories.
        months_from_start = (created_at.year - START_DATE.year) * 12 + created_at.month - START_DATE.month
        category_weights = CATEGORY_WEIGHTS.copy()
        if months_from_start >= 3:
            category_weights.extend([(8, 0.04), (7, 0.025)])
        category_id = int(weighted_choice(category_weights))
        priority = str(weighted_choice(PRIORITY_WEIGHTS))
        assigned_agent_id = choose_agent(priority)
        agent_team = AGENT_BY_ID[assigned_agent_id][1]

        was_escalated = False
        if agent_team == "Tier 1" and priority in ("P1", "P2") and random.random() < 0.20:
            was_escalated = True
        elif category_id in (4, 8) and random.random() < 0.16:
            was_escalated = True
        elif priority == "P1" and random.random() < 0.12:
            was_escalated = True

        is_open = random.random() < 0.045
        is_in_progress = (not is_open) and random.random() < 0.035
        resolution_mins = resolution_minutes(category_id, priority, was_escalated)

        if is_open:
            status = "open"
            resolved_at = None
            resolution_notes = None
        elif is_in_progress:
            status = "escalated" if was_escalated else "in_progress"
            resolved_at = None
            resolution_notes = None
        else:
            status = "resolved"
            resolved_at = created_at + timedelta(minutes=resolution_mins)
            resolution_notes = "Resolved after standard troubleshooting and user confirmation."

        requester_id = random.randint(1000, 9999)
        requester_email = f"user{requester_id}@example.com"
        ticket_rows.append((
            ticket_id,
            created_at,
            resolved_at,
            category_id,
            priority,
            status,
            assigned_agent_id,
            requester_email,
            subject_for_category(category_id),
            resolution_notes,
        ))

        if was_escalated:
            from_agent = assigned_agent_id
            from_team = AGENT_BY_ID[from_agent][1]
            if from_team == "Tier 1":
                to_agent = int(weighted_choice([(7, 0.18), (8, 0.18), (9, 0.16), (10, 0.16), (11, 0.13), (12, 0.13), (13, 0.03), (14, 0.02), (15, 0.01)]))
            elif from_team == "Tier 2":
                to_agent = int(weighted_choice([(13, 0.35), (14, 0.35), (15, 0.30)]))
            else:
                to_agent = int(weighted_choice([(13, 0.34), (14, 0.33), (15, 0.33)]))
                if to_agent == from_agent:
                    to_agent = 14 if from_agent != 14 else 15

            escalation_delay = min(max(10, int(resolution_mins * random.uniform(0.15, 0.55))), 720)
            escalated_at = created_at + timedelta(minutes=escalation_delay)
            reason = weighted_choice([
                ("Specialist required", 0.36),
                ("SLA risk", 0.24),
                ("Recurring issue", 0.16),
                ("Hardware/vendor dependency", 0.12),
                ("Engineering review needed", 0.12),
            ])
            escalation_rows.append((escalation_id, ticket_id, from_agent, to_agent, escalated_at, reason))
            escalation_id += 1

    sections = [
        "-- Synthetic application support ticket seed data\n",
        "-- Generated by scripts/generate_ticket_data.py\n",
        "BEGIN;\n",
        "TRUNCATE TABLE escalations, tickets, sla_rules, categories, agents RESTART IDENTITY CASCADE;\n",
        insert_statement("agents", ["agent_id", "agent_name", "team", "shift", "hire_date"], AGENTS),
        insert_statement("categories", ["category_id", "category_name"], CATEGORIES),
        insert_statement("sla_rules", ["priority", "response_target_minutes", "resolution_target_minutes"], SLA_RULES),
    ]

    batch_size = 5_000
    for start in range(0, len(ticket_rows), batch_size):
        sections.append(insert_statement(
            "tickets",
            ["ticket_id", "created_at", "resolved_at", "category_id", "priority", "status", "assigned_agent_id", "requester_email", "subject", "resolution_notes"],
            ticket_rows[start:start + batch_size],
        ))
    for start in range(0, len(escalation_rows), batch_size):
        sections.append(insert_statement(
            "escalations",
            ["escalation_id", "ticket_id", "escalated_from_agent_id", "escalated_to_agent_id", "escalated_at", "reason"],
            escalation_rows[start:start + batch_size],
        ))

    sections.append("COMMIT;\n")
    return "\n".join(sections)


def main() -> None:
    OUTPUT_PATH.write_text(generate_seed_sql(), encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
