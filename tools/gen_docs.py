"""Generate docs/models.md, docs/references.md, docs/api.md, references.bib from the code.

Usage: python tools/gen_docs.py
"""
import inspect
import pathlib

import fuzzyregkit as fr
from fuzzyregkit.references import REFERENCES, bibtex, cite
from fuzzyregkit.registry import REGISTRY

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "docs"

# ---------------------------------------------------------------- models.md
out = ["# Model catalogue", "",
       "Every family below is implemented in `fuzzyregkit` and tied to the article(s) it follows. "
       "Registry names can be used with `fr.make(name, **params)`. "
       "*Data types* use the axis described in [Data types](data-types.md).", "",
       "!!! note \"How to read the *Implementation* column\"",
       "    **componentwise** = the cited estimator is applied to the centre and to both spreads "
       "(exact for linear smoothers under Diamond's distance, an approximation of the cited estimator otherwise; see [Theory](theory.md)); "
       "**dedicated** = the family has its own estimation scheme.", ""]
fam = {}
for name, cls in REGISTRY.items():
    fam.setdefault(cls.family, []).append((name, cls))
for f, items in sorted(fam.items()):
    out += [f"## {f.capitalize()}", ""]
    for name, cls in items:
        impl = "componentwise" if issubclass(cls, fr.ComponentwiseRegressor) else "dedicated"
        doc = inspect.cleandoc(cls.__doc__ or "").split("\n\n")[0].replace("\n", " ")
        sig = str(inspect.signature(cls.__init__)).replace("(self, ", "(").replace("(self)", "()")
        out += [f"### `{cls.__name__}` — registry name `{name}`", "", doc, "",
                f"* **Implementation:** {impl}", f"* **Data types:** {', '.join(cls.data_types)}",
                f"* **Signature:** `{cls.__name__}{sig}`",
                "* **References:** " + "; ".join(f"[{k}](references.md#{k})" for k in cls.reference), ""]
(D / "models.md").write_text("\n".join(out))

# ---------------------------------------------------------------- references.md
status_text = {"registry": "DOI resolved at Crossref; title, first author, year matched",
               "abstract": "found through a publisher or index page; confirm details before citing",
               "classic": "classic textbook / paper cited from the author's knowledge; its DOI was NOT checked against a registry"}
out = ["# References", "",
       "Each entry carries a *check status* describing how far it was verified when the package was written. "
       "`registry` entries were matched against the Crossref record; `abstract` entries were located through "
       "a publisher or index page only, so volume, pages and author lists should be confirmed against the "
       "paper before you cite it. `classic` entries are textbooks and classical papers cited from knowledge: their details and DOIs were not registry-checked.", ""]
for k, (a, y, t, v, d, s) in REFERENCES.items():
    out += [f"<a id=\"{k}\"></a>", f"**{k}** — {cite(k)}  ", f"*check status:* `{s}` — {status_text[s]}", ""]
(D / "references.md").write_text("\n".join(out))
(ROOT / "references.bib").write_text(bibtex())

# ---------------------------------------------------------------- api.md
mods = [("fuzzyregkit.numbers", [fr.FuzzyArray]),
        ("fuzzyregkit.distances", [fr.diamond_sq, fr.coppi_sq, fr.bertoluzza_sq, fr.support_l2_sq, fr.rmse, fr.mae,
                                   fr.fuzzy_r2, fr.coverage, fr.overlap, fr.mean_width, fr.evaluate]),
        ("fuzzyregkit.utils", [fr.compare_models, fr.bootstrap_bands, fr.make_fuzzy_data]),
        ("fuzzyregkit.registry", [fr.make, fr.list_methods, fr.references_of])]
out = ["# API reference", "", "Generated from the docstrings by `tools/gen_docs.py`.", ""]
for m, objs in mods:
    out += [f"## `{m}`", ""]
    for o in objs:
        kind = "class" if inspect.isclass(o) else "def"
        out += [f"### `{o.__name__}`", "", "```python", f"{kind} {o.__name__}{inspect.signature(o) if not inspect.isclass(o) else inspect.signature(o.__init__).__str__().replace('(self, ', '(')}", "```", "",
                inspect.cleandoc(o.__doc__ or "(no docstring)"), ""]
        if inspect.isclass(o):
            for n, f in inspect.getmembers(o, inspect.isfunction):
                if not n.startswith("_") or n in ("__add__", "__sub__", "__mul__", "__getitem__"):
                    out += [f"* `{n}{inspect.signature(f)}` — {inspect.cleandoc(f.__doc__ or '').splitlines()[0] if f.__doc__ else ''}"]
            out += [""]
(D / "api.md").write_text("\n".join(out))
print("docs generated")
