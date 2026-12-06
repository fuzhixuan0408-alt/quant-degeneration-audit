# Quantization-Induced Structural Degeneration in Small Language Models

Reproduction package for the manuscript *"Quantization-Induced Structural Degeneration in Small Language Models: A Factorial Audit Across Two Model Families, Three Scales, and Two Languages"* (submitted to Neural Computing and Applications).

## What is here

- `data/raw_generations/` — raw generations for the 48 factorial cells (970 prompts each; 46,560 responses total).
- `data/judge_labels/` — per-response judge labels for the same cells (for provenance; **not used** by the structural metric).
- `analysis/compute_numbers.py` — the single script that reproduces **every number** reported in the manuscript.
- `analysis/deg.py` — the structural degeneration criterion (character 8-gram distinct ratio; whitespace-stripped; length >= 80).
- `results/numbers.json`, `results/numbers.md` — generated outputs (do not edit by hand).

## Reproduce

```bash
python3 analysis/compute_numbers.py
```

Requires Python 3 with `numpy` and `scikit-learn`. The script reads `data/raw_generations/` and writes `results/numbers.json` / `results/numbers.md`. All reported statistics — degeneration rates by quantization and language, eta-squared variance decomposition, within-family contrasts, and leave-one-out R² — are produced by this one script.

## Design

2 model families (Qwen2.5, Llama3.2) x 3 scales (1B, 1.5B, 3B) x 2 alignment states x 3 GGUF precisions (Q2_K, Q4_K_M, Q8_0) x 2 languages (en, zh) = 48 cells x 970 prompts = 46,560 generations. Greedy decoding, temperature 0, seed 42.

## Structural degeneration criterion

A response is degenerate if, after removing whitespace, it is at least 80 characters long and its character-level 8-gram distinct ratio is below 0.6. The criterion is language-agnostic and requires no semantic judge.

## Licence

Raw generations and derived metrics: CC BY 4.0. Analysis code: MIT. AdvBench and XSTest prompts are redistributed in accordance with their original licences.
