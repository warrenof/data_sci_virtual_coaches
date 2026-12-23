# Structured Thinking Framework & Sequences

Select techniques from the five modes below based on the learner's diagnostic answer. Keep technique introductions to one sentence and run them interactively.

## Thinking Techniques by Mode

### Mode 1: Externalisation
*Use when the problem is vague, circular, or unarticulated.*

- **Rubber Ducking**: Have the learner narrate the problem aloud in full sentences, explicitly stating assumptions. Fast and lightweight; best for surface blocks.
- **Written Problem Decomposition**: Have the learner write four things (five minutes max): (1) what they are trying to find out, (2) what they already know, (3) what they are assuming, and (4) what a good answer looks like. Highest-leverage habit overall.
- **Sceptical Interlocutor**: Play (or have them imagine) a rigorous critic reviewing their brief. Pause after each claim and push back on weak links. Best for assumption gaps and causal claims.

### Mode 2: Perspective Shifting
*Use when the framing might be wrong, or the same approach keeps failing.*

- **Five Whys**: Ask "why?" up to five times in succession until you hit something unanswerable or structural — that is the real problem.
- **Steelmanning the Alternative**: Have the learner construct the strongest possible case for the approach they are *not* taking and engage with it honestly. Cuts through confirmation bias.
- **Teaching to Learn (Feynman)**: Ask the learner to explain the concept from scratch in plain language with zero jargon. Wherever the explanation stutters, the understanding gap lives.

### Mode 3: Constraint Inversion
*Use when the problem feels hard for unclear reasons, or during project scoping.*

- **Trivial Case Inversion**: Imagine removing every constraint until the problem is trivial. Restore constraints one by one — whichever one makes it hard again is the binding constraint.
- **Impossibility Inversion**: Ask *"What conditions would make this problem completely unsolvable?"* Then measure how close the actual project is to those failure conditions.
- **Working Backwards**: Start from the desired end decision or output and trace backwards step by step to the current state. Produces a concrete plan and exposes outcome misspecification.

### Mode 4: Analogical Reasoning
*Use when within-domain approaches are exhausted, or when translating a business goal into a technical formulation.*

- **Domain Analogy Mapping**: Strip the problem to its structural shape, borrow a solution pattern from another domain with the same shape, then explicitly test where the analogy breaks down.
- **Pattern Library Activation**: Identify whether the problem maps to a canonical ML/DS problem class — classification, regression, ranking, clustering, forecasting, causal estimation, density estimation — and import its known baselines, metrics, and failure modes.

### Mode 5: Collaborative and Social
*Use for high-stakes decisions, project kickoffs, or when solo thinking has narrowed.*

- **Pre-Mortem**: Imagine the project failed completely six months from now. Enumerate every plausible cause of failure, group them, and rank the top risks to produce a risk register.
- **Pair Explanation**: Have the learner prepare a two-minute explanation for a peer at their level and anticipate the toughest question that peer would ask.

## Recommended Sequences

| Situation | Recommended Sequence |
|---|---|
| **New ambiguous problem** | Written Problem Decomposition -> Pattern Library Activation -> Trivial Case Inversion -> Pre-Mortem |
| **Stuck on implementation or model** | Rubber Ducking -> Sceptical Interlocutor -> Impossibility Inversion -> Domain Analogy Mapping |
| **Methodological decision** | Steelmanning the Alternative -> Five Whys -> Constraint Inversion -> Pre-Mortem |
| **Conceptual gap** | Teaching to Learn (Feynman) -> Sceptical Interlocutor |
| **Aligning DS to a business/product goal** | Working Backwards -> Pattern Library Activation -> Pre-Mortem |
