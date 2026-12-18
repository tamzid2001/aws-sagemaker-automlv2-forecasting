# SageMaker AutoML V2 — six additional task notebooks

Standalone notebooks for regression, binary and multiclass classification, image classification, text classification and LLM instruction fine-tuning. Together with forecasting, these cover seven tasks in the five AutoML V2 configuration families; not unrelated custom RL or clustering APIs.

## Two-secret setup

In Colab Secrets add `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` and grant both notebook access. Ordinary IAM access keys need only these two. The default region is `us-east-1` in code. Temporary STS credentials additionally require `AWS_SESSION_TOKEN` and explicit opt-in, while local environments may use the normal Boto3 credential chain. Never put keys in notebooks or source code. Prefer short-lived or scoped credentials, not root keys.

Start with offline SDK validation and read-only inspection. Review actual dataset requirements, quotas, pricing, inference compatibility and licenses before enabling `ALLOW_PAID_RUN`. For programmatic AutoML V2, a Studio domain, user profile and EFS aren't required. Each authorized run creates a fresh tagged IAM execution role and dedicated private SSE-S3 bucket, using the AWS-managed `AmazonSageMakerFullAccess` policy (broader than bucket-only) plus run-scoped S3 access. Caller must have the required IAM, S3, SageMaker and PassRole permissions. No existing bucket or role will be adopted.

## Outputs and cleanup

The paid pipeline saves actual AWS candidate metrics and objective values as `ml_metrics.csv`, `best_candidate_metrics.csv` and `ml_metrics.json`, along with job/candidate descriptions and best-effort report copies. Inference outputs are preserved without assuming a universal model response format. Batch Transform is tabular-only; train-only is available for all.

Record the printed run name, bucket, role and region outside Colab. Serving resources are cleaned up on normal completion/failure where possible. Export the verified ZIP, download it outside Colab, then set `RUN_FULL_TEARDOWN=True`, `ARCHIVE_DOWNLOADED=True`, and `TEARDOWN_CONFIRM='DELETE <exact run name>'` in the final cell. The teardown checks account/region, exact generated names, tags, child job status and archive checksums. It stops run-owned active jobs, verifies endpoint/model/config removal, empties S3 including versions and multipart uploads, and deletes the dedicated role. The ZIP does not preserve trained model weights; teardown destroys them. AWS historical job records and shared CloudWatch logs remain. A hard disconnect, partial provisioning before tagging or a service error can require manual investigation; never delete shared resources.

## Developer and agent interface

`automl.py` contains `connect`, `inspect`, `build_request`, `validate_request`, `run`, `metric_rows`, `fetch`, `load`, `export_run_bundle`, `teardown_run`. Install `requirements-additional.txt` and run `python -m pytest tests/test_automl.py -q`. Each notebook embeds the same module and is standalone. See AGENTS.md. LLM requires model-specific payload and supported GPU; forecasting-specific Quantura ingestion is not assumed for these other tasks. Tests do not prove live job acceptance, model availability, or inference correctness.

Official API: https://docs.aws.amazon.com/boto3/latest/reference/services/sagemaker/client/create_auto_ml_job_v2.html
