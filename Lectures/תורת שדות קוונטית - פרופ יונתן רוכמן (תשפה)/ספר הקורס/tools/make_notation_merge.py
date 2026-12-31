#!/usr/bin/env python3
"""Build data/notation_merged.json with strict topic grouping and lossless deduplication."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
rows = json.loads((DATA / "notation_rows.json").read_text(encoding="utf-8"))
by_id = {r["id"]: r for r in rows}

GROUPS = [
    {
        "title": "יחידות, קינמטיקה ומוסכמות יסוד",
        "rows": [
            {"source_id": "L01R01", "merged_ids": ["L02R01"]},
            {"source_id": "L01R02", "merged_ids": []},
            {"source_id": "L02R02", "merged_ids": []},
            {"source_id": "L03R01", "merged_ids": ["L04R01"]},
            {"source_id": "L07R02", "merged_ids": []},
            {"source_id": "L03R09", "merged_ids": []},
            {"source_id": "L04R07", "merged_ids": []},
            {"source_id": "L05R03", "merged_ids": ["L07R01"]},
            {"source_id": "L06R02", "merged_ids": []},
            {"source_id": "L09R04", "merged_ids": []},
        ],
    },
    {
        "title": "שדות קלאסיים, קוונטיזציה קנונית ושדה קליין--גורדון",
        "rows": [
            {"source_id": "L01R03", "merged_ids": []},
            {"source_id": "L01R04", "merged_ids": []},
            {"source_id": "L01R05", "merged_ids": []},
            {"source_id": "L01R06", "merged_ids": []},
            {"source_id": "L01R07", "merged_ids": []},
            {"source_id": "L01R08", "merged_ids": []},
            {"source_id": "L01R09", "merged_ids": []},
            {"source_id": "L01R10", "merged_ids": []},
            {"source_id": "L01R11", "merged_ids": []},
            {"source_id": "L01R12", "merged_ids": []},
            {"source_id": "L01R13", "merged_ids": []},
            {"source_id": "L01R14", "merged_ids": ["L02R14"]},
        ],
    },
    {
        "title": "משוואת דיראק, ספינורים וקוונטיזציה פרמיונית",
        "rows": [
            {"source_id": "L02R03", "merged_ids": []},
            {"source_id": "L02R04", "merged_ids": []},
            {"source_id": "L02R05", "merged_ids": []},
            {"source_id": "L02R06", "merged_ids": []},
            {"source_id": "L02R07", "merged_ids": []},
            {"source_id": "L02R08", "merged_ids": []},
            {"source_id": "L02R09", "merged_ids": []},
            {"source_id": "L02R10", "merged_ids": []},
            {"source_id": "L02R11", "merged_ids": []},
            {"source_id": "L02R12", "merged_ids": []},
            {"source_id": "L02R13", "merged_ids": []},
        ],
    },
    {
        "title": "אינטגרל המסלול, מצבים קוהרנטיים, גרסמן ותדירויות מצוברה",
        "rows": [
            {"source_id": "L03R02", "merged_ids": []},
            {"source_id": "L03R03", "merged_ids": []},
            {"source_id": "L03R04", "merged_ids": []},
            {"source_id": "L03R05", "merged_ids": ["L04R02"]},
            {"source_id": "L03R06", "merged_ids": ["L04R03"]},
            {"source_id": "L03R07", "merged_ids": []},
            {"source_id": "L03R08", "merged_ids": []},
            {"source_id": "L03R10", "merged_ids": ["L04R04"]},
            {"source_id": "L05R06", "merged_ids": []},
            {"source_id": "L04R05", "merged_ids": ["L03R11"]},
            {"source_id": "L03R12", "merged_ids": ["L04R06"]},
        ],
    },
    {
        "title": "תורת הפרעות, דיאגרמות פיינמן ותורת יוקאווה",
        "rows": [
            {"source_id": "L04R08", "merged_ids": []},
            {"source_id": "L04R09", "merged_ids": []},
            {"source_id": "L05R07", "merged_ids": ["L04R10"]},
            {"source_id": "L05R01", "merged_ids": []},
            {"source_id": "L05R02", "merged_ids": []},
            {"source_id": "L05R04", "merged_ids": []},
            {"source_id": "L05R05", "merged_ids": []},
            {"source_id": "L05R08", "merged_ids": []},
            {"source_id": "L05R10", "merged_ids": []},
        ],
    },
    {
        "title": "אנרגיה עצמית, אלקטרודינמיקה קוונטית (\\textenglish{QED}) ומערכות לא-מסודרות",
        "rows": [
            {"source_id": "L06R01", "merged_ids": []},
            {"source_id": "L06R03", "merged_ids": ["L09R10"]},
            {"source_id": "L06R04", "merged_ids": []},
            {"source_id": "L06R05", "merged_ids": ["L05R09"]},
            {"source_id": "L06R06", "merged_ids": []},
            {"source_id": "L06R07", "merged_ids": []},
            {"source_id": "L06R08", "merged_ids": []},
        ],
    },
    {
        "title": "טרנספורמציית האברד--סטרטונוביץ', קולון ופלזמונים (\\textenglish{RPA})",
        "rows": [
            {"source_id": "L07R03", "merged_ids": []},
            {"source_id": "L07R04", "merged_ids": []},
            {"source_id": "L07R05", "merged_ids": []},
            {"source_id": "L07R06", "merged_ids": []},
            {"source_id": "L07R07", "merged_ids": []},
            {"source_id": "L07R08", "merged_ids": []},
            {"source_id": "L07R09", "merged_ids": []},
            {"source_id": "L07R10", "merged_ids": []},
        ],
    },
    {
        "title": "תורת התגובה הלינארית, תמונת האינטראקציה ונוסחת קובו",
        "rows": [
            {"source_id": "L07R11", "merged_ids": []},
            {"source_id": "L09R01", "merged_ids": ["L08R01"]},
            {"source_id": "L08R02", "merged_ids": []},
            {"source_id": "L07R12", "merged_ids": ["L08R03"]},
            {"source_id": "L08R04", "merged_ids": []},
            {"source_id": "L08R05", "merged_ids": []},
            {"source_id": "L08R06", "merged_ids": []},
            {"source_id": "L08R07", "merged_ids": ["L09R03"]},
            {"source_id": "L08R08", "merged_ids": []},
        ],
    },
    {
        "title": "תנודות, יחסי קרמרס--קרוניג, הצגה ספקטרלית והמשכה אנליטית",
        "rows": [
            {"source_id": "L08R09", "merged_ids": []},
            {"source_id": "L08R10", "merged_ids": []},
            {"source_id": "L09R02", "merged_ids": []},
            {"source_id": "L09R05", "merged_ids": []},
            {"source_id": "L09R06", "merged_ids": []},
            {"source_id": "L09R07", "merged_ids": []},
            {"source_id": "L09R08", "merged_ids": []},
            {"source_id": "L09R09", "merged_ids": []},
        ],
    },
    {
        "title": "חבורת הרנורמליזציה (\\textenglish{RG}), וילסון--פישר ומעריכים קריטיים",
        "rows": [
            {"source_id": "L11R01", "merged_ids": ["L10R01"]},
            {"source_id": "L10R02", "merged_ids": []},
            {"source_id": "L10R03", "merged_ids": []},
            {"source_id": "L10R04", "merged_ids": []},
            {"source_id": "L10R05", "merged_ids": ["L11R02"]},
            {"source_id": "L10R06", "merged_ids": []},
            {"source_id": "L11R03", "merged_ids": []},
            {"source_id": "L10R07", "merged_ids": []},
            {"source_id": "L10R08", "merged_ids": []},
            {"source_id": "L11R04", "merged_ids": []},
            {"source_id": "L11R05", "merged_ids": []},
            {"source_id": "L11R06", "merged_ids": []},
            {"source_id": "L11R07", "merged_ids": []},
        ],
    },
    {
        "title": "חבורת הרנורמליזציה סביב משטח פרמי, אי-יציבות \\textenglish{BCS} ונוזל פרמי",
        "rows": [
            {"source_id": "L12R01", "merged_ids": []},
            {"source_id": "L12R02", "merged_ids": ["L11R08"]},
            {"source_id": "L12R03", "merged_ids": []},
            {"source_id": "L11R09", "merged_ids": []},
            {"source_id": "L12R04", "merged_ids": []},
            {"source_id": "L11R10", "merged_ids": []},
            {"source_id": "L12R05", "merged_ids": []},
            {"source_id": "L12R06", "merged_ids": []},
            {"source_id": "L12R07", "merged_ids": []},
            {"source_id": "L12R08", "merged_ids": []},
            {"source_id": "L12R09", "merged_ids": []},
        ],
    },
]

seen = []
for g in GROUPS:
    for r in g["rows"]:
        seen.append(r["source_id"])
        seen.extend(r["merged_ids"])

all_ids = set(by_id.keys())
assert len(seen) == len(all_ids), f"Count mismatch: {len(seen)} vs {len(all_ids)}, dupes={[x for x in seen if seen.count(x)>1]}, missing={all_ids - set(seen)}"
assert set(seen) == all_ids, f"Missing: {all_ids - set(seen)}, extra: {set(seen) - all_ids}"

total_rows = sum(len(g["rows"]) for g in GROUPS)
out = {"groups": GROUPS, "notes": f"Merged {len(all_ids)} original rows into {total_rows} rows across {len(GROUPS)} topic groups."}
(DATA / "notation_merged.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(out["notes"])
