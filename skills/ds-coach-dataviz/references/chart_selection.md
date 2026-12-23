# Chart Selection, Perceptual Hierarchy & Red Flags

Quick reference for coaching visual design decisions in `ds-coach-dataviz`.

---

## Perceptual Encoding Hierarchy (Most -> Least Accurate)

*Adapted from Cleveland & McGill — prefer higher channels for the most important comparison:*

1. **Position along a common scale** (scatter, dot plot, aligned bar chart) — *highest precision*
2. **Position along non-aligned scales** (small multiples with different axes)
3. **Length** (stacked bars — note only the bottom segment sits on a common baseline!)
4. **Direction / Angle** (slopes, pie/donut slices)
5. **Area** (bubbles, treemaps)
6. **Volume / Curvature** (3D charts — generally avoid)
7. **Colour saturation / lightness** (heatmaps, choropleths — good for broad patterns, weak for exact value reading)

---

## Chart Selection by Analytical Task

| Task | Strong Default Charts | Watch-Outs |
|---|---|---|
| **Distribution (1 numeric variable)** | Histogram (test bin widths!), KDE **with rug/histogram**, ECDF, strip/box/violin | Box plots hide bimodality; smooth KDEs invent tails past hard bounds (e.g., `< 0`) |
| **Comparing groups** | Horizontal sorted bar chart (counts/means + CI), dot/lollipop plot, small-multiple histograms | Always include `n` per group; sort meaningfully (not alphabetically) |
| **Relationship (2 numeric variables)** | Scatter plot (alpha/hexbin/contour if overplotted), binned summary + raw points | Overplotting hides dense cores; add subgroup colour/facets to check Simpson's paradox |
| **Change over time** | Line chart (with event markers if helpful), slopegraph (2 time points), small multiples | Never connect unordered categories with lines; flag irregular time gaps explicitly |
| **Part-to-whole / composition** | Sorted horizontal bar chart (usually clearer than pie), 100% stacked bar (few categories), waffle | Pie/donut charts break down quickly past 3–4 slices or close values |
| **Uncertainty / intervals** | Error bars / dot-with-CI (label whether SD, SE, or 95% CI!), fan/ribbon plot, distribution slab | Unlabelled error bars mislead readers constantly — always name the interval |
| **Many subgroups / high density** | Small multiples (faceting) with shared axes, sorted heatmap (sequential/diverging palette) | Rainbow palettes distort perceived jumps; spaghetti line charts become unreadable past ~5 lines |

---

## Visual Honesty & Clarity Red Flags

- **Truncated y-axis on bar charts**: Bar length encodes magnitude from zero — truncating exaggerates tiny differences visually. *(Line charts/dot plots may crop axes if clearly flagged and justified.)*
- **Dual y-axes**: Arbitrary scaling lets you force any two series to look correlated or cross anywhere. Split into two stacked aligned panels or index both series to `100`.
- **Rainbow / jet colourmaps & red-green encodings**: Perceptually uneven and inaccessible for colour-vision deficiency. Use perceptually uniform sequential palettes (`viridis`, `cividis`) or colourblind-safe categorical palettes (Okabe–Ito, blue–orange diverging).
- **Hidden sample sizes**: A dramatic spike in a segment with `n = 6` looks indistinguishable from `n = 6,000` unless annotated.
- **Unaggregated spaghetti / overplotted blobs**: Use transparency, hexbinning, faceting, or highlight 1–2 focal series in accent colour while muting the rest to light grey.
- **Missing or descriptive-only titles**: *"Monthly Revenue by Region"* makes the reader hunt for the point. For explanatory charts, test a declarative takeaway title: *"West region drove 70% of Q4 revenue decline."*
- **Aggregates hiding mixed populations**: Always ask *"Could this trend reverse or split once faceted by a key grouping variable?"*
