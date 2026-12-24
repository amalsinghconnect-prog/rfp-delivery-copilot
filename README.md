# Enterprise Cloud RFP & Delivery Copilot

An end-to-end AI application that automates enterprise RFP risk auditing, benchmarks Cloud vs. Private Local LLMs for NDA/GDPR compliance, simulates $10M deal margins, and detects downstream project schedule slippage.

## Quick Links by Role
* **For Bid Managers:** Tab 1 (RFP Risk Auditor) + Tab 3 (Go/No-Go & Margin Simulator) + [Bid & PMO Pack](docs/03_Bid_and_PMO_Pack.md)
* **For Project Managers:** Tab 4 (Automated RAID & CPI/Slippage Tracker) + [Bid & PMO Pack](docs/03_Bid_and_PMO_Pack.md)
* **For Product Managers:** Full 4-Tab Live App + [0-to-1 PRD & Metrics](docs/01_PRD.md)
* **For Solution Architects:** Tab 2 (Cloud vs. Local LLM Benchmark) + [Hybrid LLM Architecture ADR](docs/02_ADR_Hybrid_LLM.md)

## Key Highlights
* **100% Programmatic Citation Verification:** Every AI-flagged clause is verified against the exact PDF page text to prevent hallucinations.
* **Hybrid Privacy Routing:** Switch between **Gemini API (Cloud)** for speed and **Ollama / Gemma (Local On-Premise)** for strict NDA/GDPR bids ($0 API cost).
* **Commercial-to-Delivery Continuity:** High-severity RFP risks automatically feed into the Go/No-Go score, Risk Reserve %, and downstream RAID tracker.
