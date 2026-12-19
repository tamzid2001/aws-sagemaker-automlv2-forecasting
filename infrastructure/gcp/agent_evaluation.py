"""Bounded multi-turn evaluation example using Gemini platform's documented SDK.

Default is an offline plan; all tools used by the demo agent are pure simulations.
"""
import argparse
import json
from pathlib import Path

def check_inventory(service: str) -> dict:
    """Simulated infrastructure inventory. Never contacts any cloud."""
    if service in {"storage", "compute", "queue"}:
        return {"service": service, "state": "available", "simulated": True}
    return {"service":service,"state":"unknown","simulated":True}

def run(project, location, model, count, turns):
    from agentplatform import Client, types
    from google.adk.agents import Agent
    sandbox_agent = Agent(
        name="cloud_catalog_demo",
        model=model,
        instruction="Answer inventory questions only using check_inventory. Clearly label simulated results. Never deploy or delete resources.",
        tools=[check_inventory],
    )
    client = Client(project=project, location=location)
    info = types.evals.AgentInfo.load_from_agent(agent=sandbox_agent)
    scenarios=client.evals.generate_conversation_scenarios(
        agent_info=info,config={"count":count,"generation_instruction":"Exercise inventory questions, unknown services, and rejected deployment requests."}
    )
    traces=client.evals.run_inference(agent=sandbox_agent,src=scenarios,config={"user_simulator_config":{"max_turn":turns}})
    metric=types.RubricMetric.MULTI_TURN_TASK_SUCCESS
    report=client.evals.evaluate(dataset=traces,metrics=[metric,types.RubricMetric.MULTI_TURN_TOOL_USE_QUALITY])
    clusters=client.evals.generate_loss_clusters(eval_result=report,metric=metric)
    return report,clusters

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project",required=True)
    p.add_argument("--location",default="us-central1")
    p.add_argument("--model",required=True,help="Supported Gemini model ID")
    p.add_argument("--count",type=int,default=3)
    p.add_argument("--turns",type=int,default=3)
    p.add_argument("--run-paid",action="store_true")
    p.add_argument("--confirm")
    p.add_argument("--output",type=Path,default=Path("evaluation-results"))
    a=p.parse_args(argv)
    if not 1<=a.count<=10 or not 1<=a.turns<=5: p.error("Bounded 1-10 cases and 1-5 turns only")
    if not a.run_paid:
        print(json.dumps({"mode":"plan","project":a.project,"location":a.location,"model":a.model,"cases":a.count,"turns":a.turns,"tools":"simulated","cloud_calls":0},indent=2))
        return 0
    if a.confirm != f"EVALUATE {a.project} {a.location}":
        p.error("Supply exact EVALUATE <project> <location> confirmation after reviewing prices")
    report,clusters=run(a.project,a.location,a.model,a.count,a.turns)
    a.output.mkdir(parents=True,exist_ok=False)
    for filename,obj in [("metrics.json",report),("failure-clusters.json",clusters)]:
        if hasattr(obj,"model_dump"):
            content=obj.model_dump(mode="json")
        elif hasattr(obj,"to_json"):
            content=obj.to_json()
        else:
            content={"representation":str(obj)}
        (a.output/filename).write_text(json.dumps(content,default=str,indent=2))
    print("Evaluation artifacts written locally; inspect provider console for retained jobs and delete via approved resource-specific workflow.")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
