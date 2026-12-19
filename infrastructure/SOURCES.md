# Official research references and snapshot provenance

Research date: December 18, 2026. Source directories are public; the catalog has
no account-specific metadata or credentials. Catalog snapshots use the exact
installed SDK versions rather than marketing product counts. SDK API availability
depends on account, region, edition and current release.

## AWS

- Product catalog: https://aws.amazon.com/products/
- Botocore models and Boto3 client reference: https://github.com/boto/botocore ; https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/index.html
- Toolkit: https://aws.amazon.com/products/developer-tools/agent-toolkit-for-aws/
- Setup/plugins: https://docs.aws.amazon.com/agent-toolkit/latest/userguide/quick-start.html ; https://docs.aws.amazon.com/agent-toolkit/latest/userguide/plugins.html
- IAM model: https://docs.aws.amazon.com/agent-toolkit/latest/userguide/security_iam_service-with-iam.html
- Registry / IaC: https://registry.terraform.io/providers/hashicorp/aws/latest/docs
- Regional availability: https://aws.amazon.com/about-aws/global-infrastructure/regional-product-services/
- Pricing / free tier: https://aws.amazon.com/pricing/ ; https://aws.amazon.com/free/

The attached SageMaker release notes were used as a feature checklist. The
official documentation pages below describe new capabilities. The
`sagemaker_latest.py` companion uses the installed SDK model to expose input
schemas and validate offline requests. A new SDK operation may not be available
in a region or in the installed model; the script refuses unavailable operations.

| Capability | Official reference |
| --- | --- |
| Numeric inference recommendation targets | https://docs.aws.amazon.com/sagemaker/latest/dg/generative-ai-inference-recommendations-numeric-targets.html |
| Cross-account training plans via RAM | https://docs.aws.amazon.com/sagemaker/latest/dg/training-plan-resource-sharing-ram.html |
| Training plan multi-resource association | https://docs.aws.amazon.com/sagemaker/latest/dg/training-plan-associate-resource-types.html |
| SageMaker optimizer | https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-ai-optimizer-walkthrough.html |
| Glue asset cataloging | https://docs.aws.amazon.com/sagemaker/latest/dg/catalog-assets.html |
| Slurm controller resiliency | https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-controller-resiliency-slurm.html |
| Slurm managed extensions | https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-slurm-extensions.html (redirected at research time; consult current HyperPod docs) |
| Hung-job detection | https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-resiliency-slurm-hang-detection.html |
| AMI auto patching | https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-ami-auto-patching.html |
| EKS resource monitoring | https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-eks-resiliency-kubernetes-resource-monitoring-agent.html |

Numeric recommendations are benchmarks with compute cost, not a free test.
Cross-account training plan sharing/reservation purchases and cluster patching
can alter account resources and billing. Scripts only inspect shapes; these
features are not blindly enabled.

## Google Cloud

- https://github.com/google/skills
- https://cloud.google.com/blog/topics/developers-practitioners/introducing-the-google-cloud-developer-plugin-for-ai-coding-agents
- Discovery API directory and schema: https://docs.cloud.google.com/docs/discovery/list ; https://docs.cloud.google.com/docs/discovery
- Client SDK: https://github.com/googleapis/google-api-python-client
- Agent evaluation: https://docs.cloud.google.com/gemini/platform/optimize/evaluation/agent-evaluation
- Scenario simulation: https://docs.cloud.google.com/gemini/platform/optimize/evaluation/evaluate-simulated
- Evaluation workflow: https://docs.cloud.google.com/gemini/platform/optimize/evaluation/evaluate-agents
- Metrics: https://docs.cloud.google.com/gemini/platform/optimize/evaluation/manage-metrics
- Failure analysis: https://docs.cloud.google.com/gemini/platform/optimize/evaluation/view-results
- Harbor sandbox evaluation: https://docs.cloud.google.com/gemini/platform/optimize/evaluation/evaluate-harbor
- Official end-to-end evaluation notebook: https://github.com/GoogleCloudPlatform/generative-ai/blob/main/gemini/evaluation/multi_turn_agent_evaluation_with_user_simulation_metric_registration_auto_loss_analysis.ipynb
- IaC: https://registry.terraform.io/providers/hashicorp/google/latest/docs
- Pricing: https://cloud.google.com/pricing

The evaluation example is a bounded, original simulated inventory agent;
scenario generation, inference, scoring and failure analysis follow the SDK
workflow documented by the provider. No real infrastructure operations are
exposed by the simulated tool. Managed evaluation calls are explicitly paid-opt-in.

## Microsoft Azure

- ARM namespaces: https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-services-resource-providers
- Azure Resource Manager: https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview
- Azure MCP: https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview
- Azure SDK: https://github.com/Azure/azure-sdk-for-python
- Public management API specs: https://github.com/Azure/azure-rest-api-specs
- IaC: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs
- Pricing: https://azure.microsoft.com/en-us/pricing/

## Oracle Cloud Infrastructure

- https://docs.oracle.com/en-us/iaas/tools/python/latest/
- https://github.com/oracle/oci-python-sdk
- https://docs.oracle.com/en-us/iaas/Content/dev/terraform/home.htm
- https://docs.oracle.com/en-us/iaas/tools/terraform-provider-oci/latest/index.html
- https://registry.terraform.io/providers/oracle/oci/latest/docs
- https://www.oracle.com/cloud/pricing/

## Snowflake

- https://docs.snowflake.com/en/developer-guide/snowflake-python-api/reference/latest/index
- https://github.com/snowflakedb/snowflake-python-api
- https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-mcp
- https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-coding-agent
- https://docs.snowflake.com/en/developer-guide/native-apps/agents-mcp-servers
- https://registry.terraform.io/providers/snowflakedb/snowflake/latest/docs
- https://www.snowflake.com/en/pricing/

## Catalog limitations

The service file count is not a measure of independent production deployments.
SDK service models, public ARM namespaces, and collection modules are different
units. Some Google APIs cover consumer/Workspace services instead of GCP and
some services are missing from discovery. A catalog of all available services
is repeatable relative to its source version; it cannot guarantee universal
coverage of all present or future commercial offerings.
