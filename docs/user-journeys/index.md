# User Journeys

User journeys are the **primary memory** of this workspace: curated, durable
descriptions of how users move through your product. Agents read these first for
current-state context, then fetch live ticket/spec state from Jira/Confluence via
the Atlassian MCP (and refresh them on a schedule — see `tools/memory-sync/`).

Journeys are organised by funnel stage. This is a starter structure — replace the
placeholders with your product's real flows.

| Stage | Definition | Typical focus |
|-------|-----------|---------------|
| [Front funnel](Front_Funnel/index.md) | Discovery and acquisition | Homepage, search, browse, landing |
| [Mid funnel](Mid_Funnel/index.md) | Consideration and evaluation | Detail pages, comparisons, offers |
| [Bottom funnel](Bottom_Funnel/index.md) | Conversion | Cart, checkout, payment, sign-up |
| [Loyalty](Loyalty/index.md) | Retention and lifecycle | Accounts, tiers, rewards, renewals |
| [Retail / omni-channel](Retail/index.md) | In-person / cross-channel | Store, pickup, assisted flows |

---

## Journey frontmatter schema

Each journey file starts with YAML frontmatter. The `live_refs` block is what lets an
agent (and the memory-sync job) connect a journey to live Jira/Confluence state — always
fill it in so context can be fetched on demand rather than hard-coded into the doc.

```yaml
---
title: "Checkout — user journey"
status: draft            # draft | in-review | approved | deprecated
owner: "your-name"
updated: 2026-01-01
tags: [bottom-funnel, checkout]
live_refs:
  jira_epics: [PROJ-123, PROJ-456]   # epics this journey maps to
  jira_labels: [checkout]            # labels to sweep for related work
  confluence_pages: [123456789]      # spec / decision-log page IDs
---
```

See [`_journey-template.md`](_journey-template.md) for a copy-paste starting point.
