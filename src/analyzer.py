import json
import time
import re
import pymupdf
from pydantic import BaseModel, Field
from typing import List
from google import genai
import ollama

class RiskItem(BaseModel):
    clause_id: str = Field(description="Short ID like RISK-01")
    category: str = Field(description="SLA, Commercial, Technical, or Compliance")
    severity: str = Field(description="High, Medium, or Low")
    page_number: int = Field(description="Exact page number where found")
    exact_quote: str = Field(description="Verbatim 10-25 word quote from the PDF")
    risk_explanation: str = Field(description="Why this hurts margin, timeline, or compliance")
    mitigation_action: str = Field(description="Concrete bid or contract mitigation step")

class RFPAnalysisResult(BaseModel):
    risks: List[RiskItem]

def extract_pages(pdf_bytes: bytes) -> dict:
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    pages = {}
    for i, page in enumerate(doc, start=1):
        pages[i] = page.get_text("text")
    doc.close()
    return pages

def verify_citation(quote: str, page_num: int, pages_dict: dict) -> str:
    page_text = pages_dict.get(page_num, "")
    if not page_text:
        return "Unverified (Page missing)"
    clean_page = re.sub(r"\s+", " ", page_text).lower()
    clean_quote = re.sub(r"\s+", " ", quote).strip().lower()
    if len(clean_quote) >= 15 and clean_quote[:25] in clean_page:
        return "Verified"
    words = [w for w in clean_quote.split() if len(w) > 4]
    if words and sum(1 for w in words if w in clean_page) / len(words) >= 0.7:
        return "Verified"
    return "Unverified"

def build_prompt(pages_dict: dict) -> str:
    full_text = "\n\n".join([f"[PAGE {p}]\n{txt}" for p, txt in pages_dict.items()])
    return f"""You are a senior Enterprise Bid Manager and Solution Architect auditing an RFP.
Extract ONLY genuine commercial, SLA, technical, or compliance risks (do NOT flag standard boilerplate like mutual NDAs, weekly status meetings, PO invoicing, or standard vendor references).

Return ONLY valid JSON matching this exact structure:
{{
  "risks": [
    {{
      "clause_id": "RISK-01",
      "category": "Commercial",
      "severity": "High",
      "page_number": 7,
      "exact_quote": "verbatim quote from the text",
      "risk_explanation": "why this is dangerous",
      "mitigation_action": "how to mitigate or re-price"
    }}
  ]
}}

RFP DOCUMENT:
{full_text}
"""

def analyze_rfp(pdf_bytes: bytes, mode: str, api_key: str = "", local_model: str = "gemma3:4b"):
    pages_dict = extract_pages(pdf_bytes)
    prompt = build_prompt(pages_dict)
    start = time.time()

    if mode == "Cloud (Gemini API)":
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={"response_mime_type": "application/json", "response_schema": RFPAnalysisResult},
        )
        raw_json = response.text
        est_cost = 0.002  # ~3k tokens on Gemini Flash
    else:
        res = ollama.chat(
            model=local_model,
            messages=[{"role": "user", "content": prompt}],
            format="json",
        )
        raw_json = res["message"]["content"]
        est_cost = 0.0

    latency = round(time.time() - start, 2)
    parsed = json.loads(raw_json)
    risks = parsed.get("risks", [])

    for r in risks:
        r["citation_status"] = verify_citation(
            r.get("exact_quote", ""), int(r.get("page_number", 0)), pages_dict
        )

    return {
        "risks": risks,
        "latency_sec": latency,
        "est_cost_usd": est_cost,
        "mode": mode,
        "pages_count": len(pages_dict),
    }

def analyze_status_notes(notes_text: str, delayed_summary: str, mode: str, api_key: str = "", local_model: str = "gemma3:4b"):
    prompt = f"""You are an Enterprise Delivery Project Manager.
Given the delayed schedule tasks and weekly status notes below, produce:
1. Overall RAG Status (RED, AMBER, or GREEN) with a 2-sentence executive summary.
2. A bulleted list of newly extracted RAID items (Risk / Assumption / Issue / Dependency) with Owner and Severity.
3. Top 3 Decisions / Escalations needed from leadership this week.

DELAYED TASKS FROM TRACKER:
{delayed_summary}

WEEKLY STATUS NOTES:
{notes_text}
"""
    if mode == "Cloud (Gemini API)":
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        return response.text
    else:
        res = ollama.chat(model=local_model, messages=[{"role": "user", "content": prompt}])
        return res["message"]["content"]