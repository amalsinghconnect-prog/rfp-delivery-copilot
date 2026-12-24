# Product Requirements Document (PRD): Enterprise RFP & Delivery Copilot

## 1. Problem Statement
Enterprise bid and delivery teams spend 12–20 hours manually reading 50+ page RFPs to spot commercial traps (uncapped penalties, unrealistic SLAs, contradictory deadlines). Teams cannot paste confidential client RFPs into public AI chatbots due to strict NDA and GDPR restrictions.

## 2. Target Personas
* **Bid Manager:** Needs rapid Go/No-Go qualification, compliance matrices, and margin sensitivity checks.
* **Solution Architect:** Needs technical feasibility flags and privacy-compliant AI architecture.
* **Delivery Project Manager:** Needs automated RAID updates and early warning on blocked task dependencies.

## 3. Scope & Explicit Non-Goals (v1)
* **In Scope:** PDF page-indexed risk extraction, programmatic citation verification, Cloud vs. Local LLM toggle, Go/No-Go & margin simulator, automated RAID & slippage detection.
* **Non-Goals (v1):** Auto-generating 100-page proposal prose, direct Salesforce/JIRA OAuth integrations, multi-user RBAC.

## 4. Success & Guardrail Metrics
* **North Star Metric:** Time-to-First-Go/No-Go Decision (Target: < 45 mins vs. 16 hrs baseline).
* **Quality Metric:** Verified Page Citation Accuracy (Achieved: 100% on synthetic 10-page EU Healthcare RFP).
* **Guardrail Metric:** Zero external data leakage in Local Private Mode.
