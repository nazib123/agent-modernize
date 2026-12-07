import json
import os

for line in open(".env", encoding="utf8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

from openai import OpenAI

client = OpenAI(timeout=180, max_retries=3)
MODEL = "gpt-4o"

dirs = {"S1": "S1_order_validation", "S2": "S2_billing_dispute", "S3": "S3_service_activation",
        "S4": "S4_circuit_inventory", "S5": "S5_fault_escalation", "S6": "S6_contract_renewal",
        "S7": "S7_account_migration", "S8": "S8_bank_transaction"}


def gold_rules(dn):
    gs = json.load(open(f"benchmark/{dn}/gold_standard.json", encoding="utf8"))
    return gs["rules"] if "rules" in gs else gs["business_rules"]["explicit"] + gs["business_rules"]["implicit"]


def fmt(r):
    s = f'{r["id"]}: {r.get("description", "")}'
    if r.get("effect"):
        s += f' => {r["effect"]}'
    return s[:420]


PROMPT = """You are matching business rules extracted from a legacy program against a gold-standard rule list.

GOLD RULES:
{gold}

EXTRACTED RULES:
{ext}

For each gold rule, find the extracted rule that encodes the SAME behavioral decision (same trigger condition and same effect). Wording and IDs differ between the lists, so never match on ID. Match only if an implementation that enforced the extracted rule would thereby enforce the gold rule. If no extracted rule does, use null. Each extracted rule may be used for at most one gold rule.

Return JSON only: {{"matches": {{"<gold id>": "<extracted id or null>", ...}}}}"""

out = {}
ps, rs, ps_id, rs_id = [], [], [], []
for sid, dn in dirs.items():
    gold = gold_rules(dn)
    bri = json.load(open(f"results/{sid}/{sid}_bri.json", encoding="utf8"))
    bsg = json.load(open(f"results/{sid}/{sid}_bsg.json", encoding="utf8"))
    bsg_ids = {rid for n in bsg.get("nodes", []) for rid in n.get("business_rule_ids", [])}
    ext = [r for r in bri["rules"] if r["id"] in bsg_ids]
    msg = PROMPT.format(gold="\n".join(fmt(r) for r in gold), ext="\n".join(fmt(r) for r in ext))
    resp = client.chat.completions.create(model=MODEL, temperature=0, response_format={"type": "json_object"},
                                          messages=[{"role": "user", "content": msg}])
    m = json.loads(resp.choices[0].message.content)["matches"]
    gids = [r["id"] for r in gold]
    eids = {r["id"] for r in ext}
    gd = {r["id"]: r.get("description", "") for r in gold}
    ed = {r["id"]: r.get("description", "") for r in ext}
    seen, clean = set(), {}
    for g in gids:
        e = m.get(g)
        if e in eids and e not in seen:
            clean[g] = e
            seen.add(e)
    rec = len(clean) / len(gold)
    prec = len(seen) / len(ext)
    ps.append(prec)
    rs.append(rec)
    id_overlap = len(set(gids) & eids)
    ps_id.append(id_overlap / len(ext))
    rs_id.append(id_overlap / len(gold))
    out[sid] = {"gold": len(gold), "extracted": len(ext), "matched": len(clean), "precision": prec, "recall": rec,
                "mapping": clean, "judge": MODEL}
    print(f"{sid}: gold {len(gold)} ext {len(ext)} matched {len(clean)}  semantic P={prec*100:.1f} R={rec*100:.1f}   (ID-overlap P={id_overlap/len(ext)*100:.1f} R={id_overlap/len(gold)*100:.1f})")
    for g in gids:
        e = clean.get(g)
        print(f"   {g} -> {e}  | {gd[g][:62]}  ||  {(ed[e][:62] if e else '-')}")

print()
print("MEAN semantic P=%.1f R=%.1f | MEAN ID-overlap P=%.1f R=%.1f" % (
    sum(ps) / 8 * 100, sum(rs) / 8 * 100, sum(ps_id) / 8 * 100, sum(rs_id) / 8 * 100))
json.dump(out, open("results/bsg_semantic_match.json", "w", encoding="utf8"), indent=1)
