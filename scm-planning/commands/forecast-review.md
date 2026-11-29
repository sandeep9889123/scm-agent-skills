---
description: "Review forecast accuracy, bias and value added, and draft fixes for the demand review"
argument-hint: "<history CSV or description of the data>"
---

# /forecast-review

Find where forecast error and bias come from and which forecasting steps add or destroy value.

## Invocation

```
/forecast-review <history CSV or description of the data>
```

Works in any LLM: paste this file as instructions, then your data. In Claude Code it runs as a slash command.

## Before you start

Ask at most three focused questions if scope, period or data are unclear. If the user cannot answer, proceed with labelled ASSUMPTION items.

## Workflow

1. **Confirm the measurement contract.** Ask for lag, level and grain if not given; record answers as FACT and gaps as ASSUMPTION. Skill: `demand-forecasting`.
2. **Compute metrics.** Run the forecast metrics script or the forecast_accuracy connector tool. Skill: `demand-forecasting`.
3. **Segment and diagnose.** Biased, high-error, negative-FVA and intermittent SKUs with evidence-based causes. Skill: `demand-forecasting`.
4. **Draft proposals.** Override policy, model changes, data fixes with owners and tests. Skill: `demand-forecasting`.

## Approval gates

Nothing in this workflow is executed by the AI. Drafted actions carry `STATUS: PENDING HUMAN APPROVAL`.

| Action | Approver |
|---|---|
| Publishing or changing forecasts | Demand planning lead |
| Model or parameter changes | Demand planning lead with analytics owner |

## Output

Forecast accuracy report from the demand-forecasting template.

Every substantive claim is labelled FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. End with approvals pending and open questions.

## Done when

Every flagged SKU has a cause hypothesis with evidence and a proposed test.
