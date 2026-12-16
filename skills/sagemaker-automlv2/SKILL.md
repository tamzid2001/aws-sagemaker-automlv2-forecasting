---
name: sagemaker-automlv2
description: Plan, inspect, train, deploy, retrieve and clean up a single daily SageMaker AutoML V2 forecasting run, with optional Quantura archival analysis.
---

Read ../../AGENTS.md and ../../README.md relative to this file. Use forecast.py at the repository root. Start with plan (ticker, start, horizon, optional CSV/calendar) and inspect (AWS identity and quotas). Default endpoint, six algorithms, five quantiles. Explicit approval is mandatory before paid run; record the emitted recovery details. Use status, fetch, cleanup and purge with the recorded run only. Use quantura only after approval for external data transfer. Return the CSV path, job status, cleanup status and uncertainty; never print secrets or invent a cloud result.
