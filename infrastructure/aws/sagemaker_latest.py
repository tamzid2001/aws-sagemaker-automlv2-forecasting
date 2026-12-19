"""Offline plan/schema inspector for recent SageMaker, RAM and Glue workflows.

Uses the installed official botocore models, not guessed input fields. Does not
buy a training plan, create a cluster, share capacity, launch a job, or patch an
existing fleet. Provide a local request JSON for parameter validation.
"""
import argparse
import json
import sys
from pathlib import Path

TOPICS = {
 "numeric-inference-targets":("sagemaker","CreateAIRecommendationJob","https://docs.aws.amazon.com/sagemaker/latest/dg/generative-ai-inference-recommendations-numeric-targets.html"),
 "training-plan-creation":("sagemaker","CreateTrainingPlan","https://docs.aws.amazon.com/sagemaker/latest/dg/training-plans.html"),
 "training-plan-sharing":("ram","CreateResourceShare","https://docs.aws.amazon.com/sagemaker/latest/dg/training-plan-resource-sharing-ram.html"),
 "training-plan-resource-types":("sagemaker","UpdateTrainingPlan","https://docs.aws.amazon.com/sagemaker/latest/dg/training-plan-associate-resource-types.html"),
 "training-plan-inventory":("sagemaker","ListTrainingPlans","https://docs.aws.amazon.com/sagemaker/latest/dg/training-plan-associate-resource-types.html"),
 "hyperpod-create":("sagemaker","CreateCluster","https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-controller-resiliency-slurm.html"),
 "hyperpod-configuration":("sagemaker","UpdateCluster","https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-resiliency-slurm-hang-detection.html"),
 "hyperpod-ami-patching":("sagemaker","UpdateClusterSoftware","https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-hyperpod-ami-auto-patching.html"),
 "hyperpod-replace-nodes":("sagemaker","BatchReplaceClusterNodes","https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_BatchReplaceClusterNodes.html"),
 "glue-asset-inventory":("glue","GetDatabases","https://docs.aws.amazon.com/sagemaker/latest/dg/catalog-assets.html"),
}

def schema(shape,depth=0):
    if shape is None:return None
    result={"type":shape.type_name}
    if depth>=5:return result
    if shape.type_name=="structure":
        result.update(required=sorted(shape.required_members),members={n:schema(m,depth+1) for n,m in shape.members.items()})
    elif shape.type_name=="list":result["member"]=schema(shape.member,depth+1)
    elif shape.type_name=="map":result.update(key=schema(shape.key,depth+1),value=schema(shape.value,depth+1))
    enum=getattr(shape,"enum",None)
    if enum:result["enum"]=list(enum)
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("topic",choices=sorted(TOPICS))
    p.add_argument("--request",type=Path,help="Validate exact operation input from JSON, never send it")
    a=p.parse_args(argv)
    import botocore.session
    from botocore.validate import validate_parameters
    service,op,docs=TOPICS[a.topic]
    model=botocore.session.get_session().get_service_model(service)
    if op not in model.operation_names:
        print(json.dumps({"status":"operation-unavailable-in-installed-sdk","service":service,"operation":op,"documentation":docs}))
        return 2
    shape=model.operation_model(op).input_shape
    result={"mode":"offline","operation":op,"service":service,"api_version":model.api_version,"documentation":docs,"input_schema":schema(shape),"cloud_calls":0}
    if a.request:
        params=json.loads(a.request.read_text())
        if not isinstance(params,dict):p.error("Request must be a JSON object")
        if shape:validate_parameters(params,shape)
        elif params:p.error("Operation has no input fields")
        result["request_validated"]=True
    print(json.dumps(result,indent=2))
    return 0

if __name__=="__main__":
    sys.exit(main())
