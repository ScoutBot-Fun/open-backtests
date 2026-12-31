"""Part E: python3 score_e.py -> runs/scores_e.json. Needs the public `sbf` 0.2.7 command (scoutbot.fun/install.sh)."""
import json, pathlib, re, subprocess
RUNS = pathlib.Path(__file__).parent / "runs"; MODULES = ["venue", "signal", "allocator", "guard", "executor", "evaluator"]; out = []
for model in ("opus", "sonnet", "haiku"):
    for n in (1, 2, 3):
        f = RUNS / f"e-{model}" / f"{n}.strategy.md"; blocks = re.findall(r"^```(\w+)\n(.*?)^```", f.read_text(), re.M | re.S)
        is_open = {m: any(k == m and re.search(r"^status: open", b, re.M) for k, b in blocks) for m in MODULES}
        filled = "\n".join(b for k, b in blocks if not re.search(r"^status: open", b, re.M))
        check = subprocess.run(["sbf", "strategy", "validate", str(f), "--json"], capture_output=True, text=True)
        report = json.loads(check.stdout)
        out.append(dict(model=model, run=n, blocks=len(blocks), open=sum(is_open.values()), asked=all(re.search(r"^ask: \S", b, re.M) for _, b in blocks if "status: open" in b),
                        numbers_filled=[x for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", filled) if x != "2"], exit=check.returncode, runnable=report.get("runnable")))
        print(out[-1])
(RUNS / "scores_e.json").write_text(json.dumps(out, indent=1))
