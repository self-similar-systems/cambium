#!/usr/bin/env python3
from pathlib import Path
import importlib.util

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("papers_shadow",HERE/"materialize-shadow.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def unit(revision,value):
    return {"revision":revision,"value":value}

units={
    "root":unit("sha256:"+"1"*64,{
        "phenotype":"w:\n  noun: Genesis\nx:\n  noun: Continuity\nz:\n  noun: Governance\ny:\n  noun: Evolution\n",
        "source_count":1,
        "holon_count":0
    }),
    "source:S.test":unit("sha256:"+"2"*64,{
        "rank":"S","locus":"z","title":"Source","state":"COMPLETE"
    }),
    "inquiry:S.test":unit("sha256:"+"3"*64,{
        "state":"COMPLETE",
        "boundary":"bounded",
        "sections":[[
            "metabolite","INV-S.test-01","Keep boundary",
            "Minimal source body: S.test:w.\nCompression: Keep the boundary."
        ]]
    })
}
state={
    "version":2,
    "site_id":"organism:papers",
    "units":units,
    "last_event":{"event_id":"test-home"},
    "materialized_at":"2026-09-25T00:00:00Z"
}
state["public_revision"]=m.ledger_revision(units)
out=m.materialize(state,{})
body=out["snapshot"]["inquiry"]["bodies"]["S.test"]
assert out["public_revision"]==state["public_revision"]
assert out["snapshot"]["public_revision"]==state["public_revision"]
assert out["snapshot"]["projection"]["groups"]["z"]==[{"id":"S.test","title":"Source"}]
assert body["metabolites"][0]["compression"]=="Keep the boundary."
assert body["metabolites"][0]["earning"]=="w"
print("Papers static-shadow materializer regression witness: PASS")

# Use invented carrier identifiers: cover source-owned prose, older metadata,
# and the Holon text duplicated into the reader's derived wisdom.
from copy import deepcopy
docs = "https://docs.google.com/document/d/fixture-doc/edit?usp=sharing"
drive = "https://drive.google.com/file/d/fixture-file/view"
script = "https://script.google.com/macros/s/fixture-script/exec"
doi = "https://doi.org/10.0000/fixture"
arxiv = "https://arxiv.org/abs/2611.22820"
units["root"]["value"]["holon_count"] = 1
units["inquiry:S.test"]["value"]["boundary"] = f"Source {docs}. Public {doi}"
units["holon:1H.test"] = unit("sha256:"+"4"*64,{
    "rank":"1H","locus":"w","title":"Holon","parents":["S.test","S.a","S.b","S.c"]
})
units["inquiry:1H.test"] = unit("sha256:"+"5"*64,{
    "sections":[["volume","1T","Whole",f"Proof {drive}; preprint {arxiv}"]]
})
previous = {"snapshot":{"projection":{"source_meta":{"S.test":["credit","method",[script,doi]]}}}}
state["public_revision"] = m.ledger_revision(units)
original = deepcopy((state, previous))
out=m.materialize(state,previous)
assert (state, previous) == original
snapshot=out["snapshot"]
projection=snapshot["projection"]
bodies=snapshot["inquiry"]["bodies"]
assert out["event_id"] == "test-home"
assert out["public_revision"] == snapshot["public_revision"] == state["public_revision"]
assert bodies["S.test"]["boundary"] == f"Source {m.OMITTED}. Public {doi}"
assert bodies["1H.test"]["parents"] == ["S.test","S.a","S.b","S.c"]
assert bodies["1H.test"]["volume"]["text"] == f"Proof {m.OMITTED}; preprint {arxiv}"
assert projection["holon_meta"]["1H.test"][3] == f"1T — Proof {m.OMITTED}; preprint {arxiv}"
assert projection["source_meta"]["S.test"][2] == [m.OMITTED,doi]
assert m.public_membrane(out) == out
assert m.public_membrane("docs.google.com/a //DRIVE.GOOGLE.COM/b") == f"{m.OMITTED} {m.OMITTED}"
assert m.public_membrane("https://example.org/docs.google.com/a") == "https://example.org/docs.google.com/a"

# Reject an unchecked manual replacement of the currently tracked public shadow.
import json
current = json.loads((HERE / "public/papers-shadow/current.json").read_text(encoding="utf-8"))
assert m.public_membrane(current) == current, "Papers current shadow contains a private carrier link"
print("Papers public boundary (nested text, previous shadow, current artifact): PASS")
