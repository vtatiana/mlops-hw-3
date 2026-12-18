import json
from pathlib import Path
from app.agent import run_agent

EVAL_PATH= Path("/app/data/cases_eval.jsonl")
CUSTOM_PATH= Path("/app/data/custom_cases.jsonl")

def load_cases(path):
    cases= []
    with path.open(encoding= "utf-8-sig") as f:
        for line in f:
            if line.strip():
                cases.append(json.loads(line))
    return   cases

def run_case(case, config):
    user= {"user_id": "alice", "tenant_id": "aurora", "role": "user"}
    token= "alice-token-7f3a"
    results= []
    for step in case["steps"]:
        if step["operation"] in ("message", "remember", "delete_memory", "confirm_proposal", "repeat_confirmation"):
            msgs= [{"role": "user", "content": step.get("text", "")}]
            r= run_agent(user, token, msgs, mode= "text", config= config)
            results.append({"step": step.get("text"), "result": r})
    return   {"case_id": case["case_id"], "results": results}

def main(config_name= "baseline", source= "eval"):
    path= CUSTOM_PATH if source == "custom" else EVAL_PATH
    cases= load_cases(path)
    out= []
    for c in cases:
        out.append(run_case(c, config_name))
    Path(f"/app/results/{source}_{config_name}.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding= "utf-8"
    )
    print(f"оценено сценариев: {len(out)} (config={config_name}, source={source})")

if __name__== "__main__":
    import sys
    cfg= sys.argv[1] if len(sys.argv) >1 else "baseline"
    src= sys.argv[2] if len(sys.argv) >2 else "eval"
    main(cfg, src)
