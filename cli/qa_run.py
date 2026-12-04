"""blender -b -P cli/qa_run.py -- specs.json  : build each spec, print QA failures."""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from charforge import builder, qa, stage
specs = json.load(open(sys.argv[sys.argv.index("--") + 1]))
for spec in (specs if isinstance(specs, list) else [specs]):
    t = time.time()
    stage.reset_scene(); stage.studio()
    ch = builder.build(spec)
    r = qa.run(ch, pose_name=spec.get("pose", "idle") if isinstance(spec.get("pose", "idle"), str) else "")
    s = qa.summarize(r)
    print(f"== {spec.get('name')}: {s['pass']} pass / {s['warn']} warn / {s['fail']} fail  ({time.time()-t:.1f}s)")
    for f in s["failed"] + s["warnings"]:
        print("   ", f["status"].upper(), f["check"], f["part"], f["value"], f["limit"], f["note"])
