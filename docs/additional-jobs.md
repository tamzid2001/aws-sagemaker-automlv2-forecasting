# SageMaker AutoML V2 — six additional task notebooks

Standalone Google Colab notebooks for regression, binary and multiclass classification, image classification, text classification and LLM instruction fine-tuning. Together with the separately created forecasting notebook, these cover the seven concrete tasks in the five AutoML V2 configuration families. Not a substitute for unrelated SageMaker training APIs (RL, clustering, object detection).

## Run safely

Open the task notebook, use an authorized AWS account with short-lived credentials and an existing least-privilege SageMaker execution role, supply the appropriate input dataset, check AWS pricing, region, quota and instance compatibility, then explicitly authorize a paid run. Keys belong in secrets, not code. The default endpoint is temporary and cleanup is attempted in a finally block. Batch Transform is implemented for tabular models only; train-only is available for all tasks. Raw endpoint responses are retained rather than assuming a universal output schema. No cloud operations are performed on import. For disconnect recovery, keep the printed run name, bucket and region and use the S3 journal. Report references and candidate metrics are retained; actual report copies are best-effort. Purge is explicit, run-scoped and destructive to model artifacts; do not purge if you intend to redeploy. No cloud execution was tested.

## Developer and agent interface

`automl.py` contains connect, inspect, build_request, validate_request, run, metric_rows, fetch, cleanup, and purge. Install `requirements.txt`, then run `python -m pytest -q` for offline tests. Read AGENTS.md before running in an AI agent. Each notebook embeds the same module so it does not require cloning the repo. Use `run` with explicit named task, dataset paths, instance and authorization; never execute paid jobs automatically. LLM requests require model-specific payloads and an appropriate GPU instance. Forecasting-specific Quantura ingestion is not assumed to support these task outputs.

Official API: https://docs.aws.amazon.com/boto3/latest/reference/services/sagemaker/client/create_auto_ml_job_v2.html
