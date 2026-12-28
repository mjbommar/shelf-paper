# SHELF: A Synthetic Harness for Multi-Task Bibliographic Benchmarking

LaTeX source for the SHELF paper,
[arXiv:2609.03047](https://arxiv.org/abs/2609.03047). The built PDF is
[`main.pdf`](main.pdf).

SHELF, the Synthetic Harness for Evaluating LLM Fitness, is a Python system
that turns labelled taxonomies, writing specifications, and a generation
budget into controlled benchmark data and evaluation tasks. The first release
contains 62,899 model-written documents based on Library of Congress
vocabularies, with tasks for classification, clustering, retrieval, pair
classification, and instruction retrieval.

## Replication

This repository holds the paper only. Everything needed to reproduce its
numbers is public elsewhere:

- **Code and stored results:**
  [github.com/mjbommar/shelf-benchmark](https://github.com/mjbommar/shelf-benchmark).
  The per-task result files are kept under `results/`, so any table can be
  rebuilt without rerunning a model.
- **Data:**
  [huggingface.co/datasets/mjbommar/SHELF](https://huggingface.co/datasets/mjbommar/SHELF).

To check every table number in this paper against the stored result files,
clone both repositories side by side and run, from `shelf-benchmark`:

```bash
uv run python scripts/verify_paper_numbers.py --paper ../shelf-paper
```

## Building

```bash
make pdf        # the paper
make check      # style and reference gates
make arxiv      # arXiv source bundle
make doctor     # audit the toolchain
```

CI builds with TeX Live 2025 and `uv`. `paper.yaml` is the single source of
the title, authors, abstract, and venue settings.

## Corrections

The version here corrects the pair-classification and instruction-retrieval
tables (Tables 6 and 7) of arXiv v1. Thanks to Spilios Dimakopoulos, who
rebuilt the tables from the released result files and reported the errors.

## License

The paper text, figures, and PDF are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The build scripts
and LaTeX template code are under the MIT License in [`LICENSE`](LICENSE).
