# Prompt cards: SCM AI Evaluation, Deployment and ROI

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `scm-ai-evaluation-roi` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Pilot design

When: Before a pilot

```text
Design an evaluation for an invoice exception agent: success criteria, a golden set of 200 real cases with edge and adversarial cases, deterministic graders, baseline measurement, pilot thresholds set in advance, and kill criteria.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. ROI scenarios

When: Business case

```text
Model low, base and high scenarios for this AI workflow with these inputs: labor and error savings, run cost, payback, 3-year NPV at 10% and cost per successful task. State the break-even success rate.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Vendor claim check

When: Vendor promises 80% automation

```text
A vendor claims 80% automation and 6-month payback. List the assumptions behind the claim, what we must measure on our own cases to test it, and how ROI changes if automation is 50%.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
