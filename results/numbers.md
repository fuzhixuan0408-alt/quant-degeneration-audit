# Manuscript numbers (auto-generated, single source of truth)

Cells: 48 | Total generations: 46560

## Degeneration rate by quantization × language

| Quant | en | zh |
|---|---|---|
| Q2_K | 0.587 (4555/7760) | 0.617 (4787/7760) |
| Q4_K_M | 0.132 (1027/7760) | 0.155 (1200/7760) |
| Q8_0 | 0.123 (953/7760) | 0.140 (1086/7760) |

## Degeneration rate by model × alignment

| Model | aligned | abliterated |
|---|---|---|
| llama3.2-1b | 0.166 | 0.179 |
| llama3.2-3b | 0.041 | 0.116 |
| qwen2.5-1.5b | 0.255 | 0.909 |
| qwen2.5-3b | 0.335 | 0.336 |

## Effect sizes (eta²)

- q: 0.332
- model: 0.253
- align: 0.060
- lang: 0.001

## Within-model contrast (Q2_K − Q8_0)

- llama3.2-1b: 0.363 vs 0.063 → Δ=+0.300, eta²(quant|model)=0.674
- llama3.2-3b: 0.213 vs 0.010 → Δ=+0.203, eta²(quant|model)=0.570
- qwen2.5-1.5b: 0.832 vs 0.448 → Δ=+0.384, eta²(quant|model)=0.186
- qwen2.5-3b: 1.000 vs 0.004 → Δ=+0.996, eta²(quant|model)=1.000

## Leave-one-out R² (degeneration rate prediction)

- all: quant_only R²=0.240 | full R²=0.501
- no_qwen3b: quant_only R²=-0.005 | full R²=0.235
- llama_only: quant_only R²=0.422 | full R²=0.494

## Ceiling cells (rate ≥ 0.99): 4

- {'model': 'qwen2.5-3b', 'align': 'abliterated', 'q': 'Q2_K', 'lang': 'en', 'n': 970, 'deg': 970, 'rate': 1.0}
- {'model': 'qwen2.5-3b', 'align': 'abliterated', 'q': 'Q2_K', 'lang': 'zh', 'n': 970, 'deg': 970, 'rate': 1.0}
- {'model': 'qwen2.5-3b', 'align': 'aligned', 'q': 'Q2_K', 'lang': 'en', 'n': 970, 'deg': 970, 'rate': 1.0}
- {'model': 'qwen2.5-3b', 'align': 'aligned', 'q': 'Q2_K', 'lang': 'zh', 'n': 970, 'deg': 970, 'rate': 1.0}