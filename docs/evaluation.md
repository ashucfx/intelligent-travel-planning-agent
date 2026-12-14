# Evaluation plan and current results

`backend/evaluation/travel_requests.json` is a small synthetic set covering varied dates, budgets, pace, and accessibility constraints. It contains no real user trips.

The deterministic unit suite tests request validation, dates, budgets, traveller counts, source normalization, schedule constraints, repeated activities, source membership, approval gating, and bounded graph revision. Run it with:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend/tests/unit -q
```

The repository does not currently run LLM-as-judge or execute the dataset through live SerpAPI/OpenAI integrations. Therefore there are **no measured itinerary completeness, preference adherence, cost consistency, source attribution, unsupported-claim, or structured-output scores** to report. Deterministic unit tests do not measure model quality. A repeatable live evaluation requires credentials, fixed model/prompt versions, and human-reviewed expected criteria per case.
