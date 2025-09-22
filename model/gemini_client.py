import os, json
API_KEY = os.getenv("GEMINI_API_KEY")
def call_gemini(prompt):
    # Replace with real HTTP/SDK call. Use temperature=0, max tokens appropriate, request JSON.
    # Return parsed dict
    # Example placeholder:
    return {
      "fundamental_score": 0.7,
      "thesis": "Example",
      "supporting_points":["pt1"],
      "red_flags":["flag1"],
      "numeric_metrics":{"roe":0.12,"revenue_yoy":0.03,"net_margin":0.08,"debt_equity":1.1}
    }
