PROMPT = """
You are an expert equity analyst. Use ONLY the document excerpts and headlines below.

Ticker: {ticker}
As-of: {as_of}

Documents:
{docs}

Headlines:
{news}

Instructions:
- Provide STRICT JSON with fields:
  - fundamental_score: number 0.0..1.0
  - thesis: short string
  - supporting_points: array of strings
  - red_flags: array of strings
  - numeric_metrics: {{roe: number|null, revenue_yoy: number|null, net_margin: number|null, debt_equity: number|null}}

- Do NOT invent numbers. If a metric is not present in docs, return null.
Return JSON only.
"""
