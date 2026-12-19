"""Generate exactly one standalone CLI entry point per catalog record."""
from __future__ import annotations
import json
import pprint
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROVIDERS = ("aws","gcp","azure","oci","snowflake")

def filename(service: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9._-]", "_", service)
    if stem in (".", "..", ""):
        raise ValueError("Unsafe service identifier")
    return stem + ".py"

def render(provider, spec):
    return (
        f"\"\"\"{provider} {spec['id']} provider SDK discovery and offline request planning.\n"
        "Generated from the official service catalog snapshot. No cloud calls on import.\n"
        "\"\"\"\n"
        "from pathlib import Path\nimport sys\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parents[2]))\n"
        "from cloud_catalog import run_service\n\n"
        f"PROVIDER = {provider!r}\n"
        f"SERVICE = {pprint.pformat(spec,sort_dicts=True,width=100)}\n\n"
        "def main(argv=None):\n    return run_service(PROVIDER, SERVICE, argv)\n\n"
        "if __name__ == '__main__':\n    sys.exit(main())\n"
    )

def generate():
    counts={}
    for provider in PROVIDERS:
        catalog=json.loads((ROOT/provider/"catalog.json").read_text())
        target=ROOT/provider/"services";target.mkdir(exist_ok=True)
        expected={}
        for spec in catalog["services"]:
            name=filename(spec["id"])
            if name.casefold() in {n.casefold() for n in expected}:raise ValueError(f"Collision {name}")
            expected[name]=render(provider,spec)
        for name,content in expected.items():
            (target/name).write_text(content,encoding="utf-8")
        # Do not delete unexpected files; report drift for review.
        unexpected=set(p.name for p in target.glob("*.py"))-set(expected)
        if unexpected: raise ValueError(f"Unexpected files for {provider}: {sorted(unexpected)}")
        counts[provider]=len(expected)
    return counts

if __name__=="__main__":
    print(json.dumps(generate(),indent=2))
