---
description: "Assemble a supplier onboarding or reassessment decision file (WF-0098)"
argument-hint: "<supplier documents and screening results>"
---

# /onboard-supplier

Work only with suppliers that meet risk and compliance standards, with a complete decision file.

Workflow: WF-0098 (see docs/WORKFLOW_LIBRARY.md). Steps are an ASSUMPTION about your process until your process owner confirms them.

## Invocation

```
/onboard-supplier <supplier documents and screening results>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Tier the supplier.** Criticality, data access, spend, single source. Skill: `supplier-onboarding-due-diligence`.
2. **Check documents and screening.** Run the onboarding check; route hits to compliance. Skill: `supplier-onboarding-due-diligence`.
3. **Add risk signals.** Financial, country, cyber and ESG context. Skill: `supplier-risk-monitoring`.
4. **Prepare decision options.** Approve, conditions, reject with evidence; approver named. Skill: `supplier-onboarding-due-diligence`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Approval decision | Supplier risk analyst; risk committee for critical |
| Vendor master and bank details | Vendor master team, segregated |
| Sanctions hits | Compliance officer |

## Output

Decision file per supplier with status, gaps and approver.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

The approver can decide without asking for more documents, or the gaps are listed.
