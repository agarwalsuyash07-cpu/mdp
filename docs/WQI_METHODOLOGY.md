# WQI Methodology

## Formula

```
WQI = Σ (wᵢ × qᵢ)
```

Where `wᵢ` is the weight of parameter `i` and `qᵢ` is its normalized quality score in [0, 100].

## Weights (default, adjustable via UI)

| Parameter   | Weight | Rationale |
|-------------|--------|-----------|
| pH          | 0.30   | Direct indicator of chemical balance |
| Turbidity   | 0.25   | Correlates with pathogen load |
| TDS         | 0.25   | Dissolved solids affect taste and health |
| Temperature | 0.20   | Affects biological activity |

Weights must sum to 1.0. Adjustable via `PUT /config/weights`.

## Normalization Function

Each parameter uses a piecewise function:

```
q(x) = 
  100                              if x ∈ [ideal_low, ideal_high]
  100 - 30 × (dist_to_ideal/span)  if x ∈ safe range but outside ideal
  max(5, 70 × exp(-dist/half_span)) if x outside safe range
```

This gives:
- **100** at ideal → full score
- **70** at safe edge → passing but penalized
- **5** floor → never zero to avoid catastrophic single-parameter domination

## Classification Thresholds

| WQI Range | Class    | Action |
|-----------|----------|--------|
| 80–100    | Safe     | No action required |
| 50–79     | Moderate | Monitor; consider preventive treatment |
| 0–49      | Unsafe   | Immediate purification required |

## Safe Ranges Reference

| Parameter   | Safe Range    | Ideal Range | Unit |
|-------------|---------------|-------------|------|
| pH          | 6.5 – 8.5     | 6.8 – 7.5   | pH   |
| Turbidity   | 0 – 5         | 0 – 1       | NTU  |
| TDS         | 0 – 500       | 50 – 300    | ppm  |
| Temperature | 5 – 30        | 15 – 25     | °C   |

*References: WHO Guidelines for Drinking-water Quality (4th edition), BIS 10500:2012*
