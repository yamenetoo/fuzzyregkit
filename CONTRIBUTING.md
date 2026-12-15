# Contributing

1. `pip install -e ".[test,docs,plot]"`
2. Add a model: subclass `ComponentwiseRegressor` (or `FuzzyRegressor`), set `reference` (keys that exist in
   `src/fuzzyregkit/references.py`), `family` and `data_types`, register it in `registry.py`.
   **A model without a published source will not be accepted.**
3. Add an entry to `REFERENCES` with an honest `status` (`registry` only if the DOI was matched at Crossref).
4. `pytest`, then `python tools/gen_docs.py` and `python tools/make_figures.py` (needs pdflatex, pdftocairo).
