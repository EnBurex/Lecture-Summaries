import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
DATA = Path(__file__).resolve().parents[1] / "data"
DATA.mkdir(parents=True, exist_ok=True)

INDEX_SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "term_he": {"type": "string"},
            "term_en": {"type": "string"},
            "parent_he": {"type": "string"},
            "parent_en": {"type": "string"},
            "line": {"type": "integer"},
            "anchor": {"type": "string"},
        },
        "required": ["term_he", "term_en", "parent_he", "parent_en", "line", "anchor"],
    },
}

CANON = """
Canonical Hebrew forms to reuse whenever the concept matches (so entries from different lectures merge):
- פונקציית גרין (Green's function) — use as parent for variants: מפגרת / מקדימה / מסודרת-זמן / מצוברה / חופשית
- דיאגרמות פיינמן (Feynman diagrams) — parent for: כללי פיינמן, גורמי סימטריה, דיאגרמות מחוברות, וכו'
- חבורת הרנורמליזציה (Renormalization group, RG)
- תדירויות מצוברה (Matsubara frequencies); סכומי מצוברה (Matsubara sums)
- אינטגרל מסלול (Path integral) — parent for: מצבים קוהרנטיים, משתני גרסמן...
- נוזל פרמי (Fermi liquid); משטח פרמי (Fermi surface)
- משוואת דיראק (Dirac equation); מטריצות גאמה (Gamma matrices)
- משוואת קליין–גורדון (Klein-Gordon equation)
- תורת התגובה הלינארית (Linear response theory); נוסחת קובו (Kubo formula)
- משפט הפלקטואציה–דיסיפציה (Fluctuation-dissipation theorem)
- יחסי קרמרס–קרוניג (Kramers-Kronig relations); הצגה ספקטרלית (Spectral representation)
- טרנספורמציית האברד–סטרטונוביץ' (Hubbard-Stratonovich transformation)
- קירוב הפאזה האקראית (Random phase approximation, RPA)
- ריסון לנדאו (Landau damping); אנרגיה עצמית (Self-energy); קוואזי-חלקיק (Quasiparticle)
- נקודת שבת (Fixed point); נקודת השבת של וילסון–פישר (Wilson-Fisher fixed point)
- סיבתיות (Causality); משפט נתר (Noether's theorem); טנזור האנרגיה–תנע (Energy-momentum tensor)
- משתני גרסמן (Grassmann variables); מצבים קוהרנטיים (Coherent states)
- תורת יוקאווה (Yukawa theory); תורת phi^4  -> write term_he as "תורת $\\phi^4$"
"""


def index_prompt(n):
    path = BASE / f"הרצאה {n:02d}" / "summary.tex"
    return f"""Index-term curation for a Hebrew LaTeX lecture (QFT course, lecture {n}).

Read the WHOLE file {path} (it is ~700-1150 lines; read it in chunks with line numbers). You must NOT edit any file. You only return data via `finish`.

Goal: choose 18-28 key index entries for a back-of-book index of the combined course notes: important concepts, named equations/theorems/effects/methods/approximations, key physical phenomena, and named objects. Prefer the location where each term is DEFINED or first substantively explained in this lecture (not merely mentioned). Avoid trivial words. Sub-entries are allowed via parent_he/parent_en (e.g. parent "פונקציית גרין", term "מפגרת"); leave parent fields as "" for top-level entries.
{CANON}
For each entry return:
- term_he: Hebrew display form of the term (nominative, singular where natural, no trailing punctuation). Inline math allowed as $...$ only if unavoidable. If the term is inherently Latin (e.g. QED, BCS) write it as a Hebrew phrase where natural (e.g. "אלקטרודינמיקה קוונטית") and put the acronym in term_en.
- term_en: English term (plain ASCII, may include an acronym in parentheses), or "" if none.
- parent_he / parent_en: parent entry for sub-entries, or "".
- line: 1-based line number in {path.name} where the anchor occurs. It MUST be after the first line that starts with "\\section{{" (i.e. in the lecture body, not on the cover/glance/notation-table pages).
- anchor: an EXACT substring (copy characters exactly, 3-60 chars) of that line, usually the term itself as it appears in the text. An invisible \\index{{...}} command will be inserted immediately AFTER the anchor, so the end of the anchor must be in plain TEXT mode:
  * NOT inside inline math $...$ or display math (\\[...\\], equation, align, gather environments);
  * NOT inside the argument of \\section, \\subsection, \\caption, \\label, \\timestamp, \\eqref/\\ref, \\href, or the title argument of \\begin{{defbox}}{{...}}, \\begin{{rulebox}}{{...}}, \\begin{{aibox}}{{...}};
  * NOT inside a tabular/table cell, tikzpicture, or figure environment;
  * inside \\textbf{{...}} or \\textenglish{{...}} is fine (the end of the anchor may be just before the closing brace).
  * The anchor should be unique on its line if possible (the first occurrence on the line is used).

Double-check every (line, anchor) pair against the file before finishing. Return the array via finish."""


NOTATION_PROMPT = f"""Merge the notation tables of a 12-lecture Hebrew QFT course into ONE topic-grouped table.

Read {DATA / 'notation_rows.json'}: 127 rows, each {{id, lecture, meaning, symbol}} in LaTeX (Hebrew prose with inline math). You must NOT edit any file; return data via `finish`.

Task:
1. Organize ALL rows into 6-10 topic groups, ordered pedagogically following the course (e.g. units/kinematics & conventions; classical & quantized fields, operators and states; Dirac/fermions; path integrals, coherent states, Grassmann & Matsubara/thermal; perturbation theory, Feynman diagrams, Green's functions & self-energy; Hubbard-Stratonovich/RPA/plasmons; linear response, Kubo, FDT, Kramers-Kronig, spectral functions; renormalization group & fixed points; Fermi-surface RG, BCS & Fermi liquid). Choose the Hebrew group titles yourself (short, plain Hebrew; inline math or \\textenglish{{...}} allowed).
2. Within a group, order rows sensibly (generally by lecture, then original order).
3. De-duplicate STRICTLY: two or more rows may be merged only if they define the SAME set of symbols with the SAME meaning (e.g. the repeated "natural units / metric" rows, or identical beta=1/T rows). If rows only partially overlap (share some symbols but also define others, or the meaning differs), DO NOT merge them; keep them as separate rows. The same symbol used with different meanings in different lectures must stay as separate rows.
4. You never rewrite text. For a merged row, pick ONE of the duplicates as `source_id` (the most complete/precise one); the others go to `merged_ids`. For unmerged rows `merged_ids` is [].
5. Every one of the 127 ids must appear exactly once overall (either as a source_id or inside some merged_ids). Verify this count before finishing.

Return: {{"groups": [{{"title": "...", "rows": [{{"source_id": "L01R01", "merged_ids": ["L02R01"]}}, ...]}}, ...], "notes": "short summary of what was merged and why"}}"""

NOTATION_SCHEMA = {
    "type": "object",
    "properties": {
        "groups": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "rows": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "source_id": {"type": "string"},
                                "merged_ids": {"type": "array", "items": {"type": "string"}},
                            },
                            "required": ["source_id", "merged_ids"],
                        },
                    },
                },
                "required": ["title", "rows"],
            },
        },
        "notes": {"type": "string"},
    },
    "required": ["groups", "notes"],
}


async def do_index(n):
    res = await agent(index_prompt(n), schema=INDEX_SCHEMA, role=f"Index terms lec {n:02d}")
    (DATA / f"index_lec{n:02d}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"lecture {n}: {len(res)} index entries")
    return len(res)


async def do_notation():
    res = await agent(NOTATION_PROMPT, schema=NOTATION_SCHEMA, role="Notation table merger")
    (DATA / "notation_merged.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    log("notation: " + str(len(res["groups"])) + " groups. " + res["notes"][:500])
    return 0


phase("Curate")
items = ["notation"] + list(range(1, 13))
results = await parallel(items, lambda it: do_notation() if it == "notation" else do_index(it))
print(results)
