# Prompt cards: SCM Data Connector Setup

Portable prompts for any LLM (Claude, ChatGPT, Gemini, Copilot, local models). Paste a prompt, then attach or paste your data. If the `scm-connector-setup` skill is installed the model loads it; if not, the rules line keeps the output safe.

## 1. Export mapping

When: Connecting ERP data

```text
Map our SAP purchase order and invoice exports to the invoice_lines contract: which fields come from which tables, which need joins, and what to verify with the system owner. Mark each mapping as INFERENCE until confirmed.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 2. Contract check

When: An analysis looks wrong

```text
Validate this CSV against the freight_invoices contract and explain each issue in plain terms with the fix.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```

## 3. Client set-up

When: Using the connector

```text
Give me the exact steps to run the scm-agent-skills connector for my AI tool (I will tell you which), including the config snippet and a known-answer test, with the security checks.

Rules: label claims FACT, INFERENCE, ASSUMPTION, ESTIMATE or UNKNOWN. Do not execute or claim to execute any action; mark proposed actions STATUS: PENDING HUMAN APPROVAL with the approver. If data is missing, say UNKNOWN and what is needed.
```
