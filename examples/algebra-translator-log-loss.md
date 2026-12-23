# Worked Example: `ds-coach-algebra-translator` — Unpacking Binary Log-Loss

This short transcript illustrates how [ds-coach-algebra-translator](../skills/ds-coach-algebra-translator/SKILL.md) reads dense notation aloud with action verbs, follows the **Semantic Wave**, and introduces one symbol at a time instead of jumping to derivations.

---

**Learner:**
> I keep staring at the binary cross-entropy loss formula and my brain freezes:
> $$L = -\frac{1}{N}\sum_{i=1}^{N} \left[ y_i \log(\hat{p}_i) + (1 - y_i)\log(1 - \hat{p}_i) \right]$$
> Can you translate what it is *actually doing*?

**Coach (`ds-coach-algebra-translator`):**
> Completely normal reaction — that formula packs a whole Python `for` loop and an `if/else` branch into one line of symbols. Let's unpack it piece by piece, starting from the inside out.
>
> First, let's translate just one new symbol:
> - `Σ` -> *avoid saying:* "do the sigma" or "the sum" -> *say instead:* **"add up every value as we loop from row 1 through row N."**
>
> Now let's read the core inside the brackets aloud using **action verbs**, from innermost parentheses outward:
>
> 1. **Take** `y_i`, the true label for row `i` (either `0` or `1`).
> 2. **Multiply** `y_i`, the true label, by `log(p̂_i)`, the logarithm of the model's predicted probability for class `1` on row `i`.
> 3. **Separately, subtract** `y_i`, the true label, from `1`, and **multiply** that remainder by `log(1 - p̂_i)`, the logarithm of the model's predicted probability for class `0`.
> 4. **Notice the clever trick**: because `y_i` is only ever `0` or `1`, one of those two halves turns off completely on every single row!
>    - If `y_i = 1`, keep `log(p̂_i)` and zero out the second half.
>    - If `y_i = 0`, zero out the first half and keep `log(1 - p̂_i)`.
> 5. **Add up** that penalty score across all `N` rows, **divide by** `N` (taking the average), and **flip the sign** with `-` so that worse mistakes become positive numbers instead of negative ones.
>
> Let's test it with trivial numbers on **one row** where the true label `y_i = 1` (say, a fraud transaction):
> - Confident right prediction (`p̂_i = 0.9`): `-log(0.9) ≈ 0.11` (tiny penalty).
> - Confident wrong prediction (`p̂_i = 0.1`): `-log(0.1) ≈ 2.30` (huge penalty!).
>
> **Reconnecting back to the formula**: that entire equation is simply asking: *"On average across all rows, how surprised was the model by the true label — with extra harsh punishment for confident mistakes?"*
>
> **Your turn:** looking at the second half `(1 - y_i) * log(1 - p̂_i)`, what number pops out for a single row when `y_i = 0` and the model confidently predicts `p̂_i = 0.9`?
