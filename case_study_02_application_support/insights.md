# Application Support Ticket Analytics Insights

## 1. Ticket Status Mix

The support desk has 8,000 tickets in the dataset. Most are resolved: 7,376 tickets, or 92.20% of total volume. Open and in-progress tickets are relatively small at 4.33% and 3.28%, while only 0.20% are currently sitting in escalated status.

This suggests the desk is keeping up with intake overall. The bigger operational question is not backlog size, but whether resolved tickets are meeting SLA targets and whether certain categories create repeat pain.

## 2. Ticket Volume By Category

Password Reset is the highest-volume category with 1,703 tickets, followed by Access Request at 1,352. VPN Issue, Software Install, and Email Issue form the middle of the workload.

The volume mix is realistic for an internal service desk: high-frequency access and credential work dominates the queue, while more complex categories such as Hardware Failure and Application Error appear less often but create more operational risk.

## 3. SLA Breach Rate By Priority

SLA breach rates range from 28.43% for P1 tickets to 36.28% for P4 tickets. P2 and P3 both breach at 31.67%.

The relatively high P4 breach rate suggests lower-priority work may be aging in the queue while urgent tickets receive more active attention. That is common operationally, but it can still create user dissatisfaction if "low priority" becomes "forgotten."

## 4. Average Resolution Time By Category

Hardware Failure has the slowest average resolution time at 26.46 hours, followed by Application Error at 25.09 hours and Network Connectivity at 18.63 hours. Password Reset and Access Request are fastest at 4.95 and 5.94 hours.

This split is exactly what a support manager would expect: simple access workflows resolve quickly, while hardware and application issues require troubleshooting, coordination, or engineering/vendor involvement.

## 5. Ticket Volume By Staffing Window

Ticket volume is highest on Monday, especially around 9 AM and 10 AM. Weekend volume is much lower, with Saturday and Sunday showing only a fraction of weekday demand.

The staffing implication is straightforward: Monday mornings need the strongest coverage. The desk could also use lighter weekend staffing unless SLA commitments require full coverage.

## 6. Agent Performance

Tier 1 agents handle the most volume, with Maya Bennett, Noah Clarke, Olivia Doyle, and Liam Fitzgerald each handling more than 800 tickets. Tier 3 agents handle fewer tickets but show strong SLA compliance, with Daniel White and Charlotte Smith ranked first and second.

This reflects the normal support model: Tier 1 carries intake volume, while Tier 2 and Tier 3 handle more specialized work. Agent comparison should therefore be interpreted within team context rather than as a simple leaderboard.

## 7. Weekly Rolling Resolution Time

Weekly average resolution time fluctuates between roughly 10 and 15 hours. The four-week rolling average stays mostly around 12-13 hours, ending at 12.83 hours in the final week.

The team is not clearly getting dramatically faster or slower. The rolling average is relatively stable, with temporary spikes that would be worth reviewing against incident weeks or staffing gaps.

## 8. Categories With Increasing Volume

Access Request, Email Issue, and Hardware Failure each show at least 3 consecutive months of increasing ticket volume. Access Request rose from 202 tickets to 236 over its increasing streak.

These categories deserve process review. Access Request growth could indicate onboarding or permission workflow friction, while increasing Hardware Failure volume may indicate an aging device fleet or vendor issue.

## 9. Escalation Impact

Escalated tickets take meaningful additional time after escalation. Tier 1 to Tier 2 escalations average 18.37 total resolution hours, while Tier 2 to Tier 3 averages 24.43 hours. Tier 1 to Tier 3 is slowest at 29.54 hours.

The fastest escalation path is Tier 3 to Tier 3, but that path has low volume. The operational focus should be on reducing unnecessary Tier 1 to Tier 3 jumps and improving routing accuracy at the first escalation point.

## 10. Problem Categories

Application Error has a 76.11% SLA breach rate, a 25.09-hour average resolution time, an 18.45% escalation rate, and worsening volume. Network Connectivity is also worsening, with a 54.96% SLA breach rate and 18.63-hour average resolution time.

These are the strongest candidates for engineering or infrastructure escalation. Password Reset and Access Request create high volume, but Application Error and Network Connectivity create deeper service quality risk.
