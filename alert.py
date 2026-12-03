"""Persist vacancy state and request a GitHub failure notification only on changes."""
import json
from pathlib import Path
from datetime import datetime, timezone
import os, sys
import monitor

STATE=Path("monitor-state.json")
def transition(previous, matches, error=None):
    if error is not None:
        # Never clear known rooms on an unsuccessful query.
        updated={"active":previous.get("active",{}),"error":True}
        return updated, ([] if previous.get("error") else ["UR API ERROR: "+error])
    active={r["id"]:r for r in matches}
    new=[r for key,r in active.items() if key not in previous.get("active",{})]
    return {"active":active,"error":False}, new

def main():
    previous=json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    try:
        monitor.main()
        result=json.loads(Path("current.json").read_text(encoding="utf-8"))
        updated,alerts=transition(previous,result["matches"])
        error=None
    except Exception as exc:
        error=f"{type(exc).__name__}: {exc}"
        print("API CHECK FAILED:",error,flush=True)
        updated,alerts=transition(previous,[],error)
        result={"checked_at":datetime.now(timezone.utc).isoformat(),"error":error,"matches":None}
    if not STATE.exists() or previous!=updated:
        STATE.write_text(json.dumps(updated,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print("NEW ALERTS:",json.dumps(alerts,ensure_ascii=False,indent=2),flush=True)
    report={"result":result,"new_alerts":alerts,"recovered":bool(previous.get("error") and not updated["error"])}
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f:
        f.write("## UR vacancy check\n\n"+("New vacancy / API error alert\n\n" if alerts else "No new alert\n\n")+"~~~json\n"+json.dumps(report,ensure_ascii=False,indent=2)+"\n~~~\n")
    with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as f:
        f.write("alert="+("true" if alerts else "false")+"\n")
        f.write("error="+("true" if error else "false")+"\n")
if __name__=="__main__": main()
