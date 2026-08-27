---
name: applied-ml-project-scoping
description: "Use when evaluating or planning an applied machine-learning project; establish prediction unit, claim, label, dataset access, feature compatibility, granularity, population, leakage, and delivery risk before choosing architecture or algorithms."
metadata:
  author: "LLM Wiki contributors"
  version: "1.0.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "machine-learning, project-scoping, datasets, feasibility"
---

# Applied ML Project Scoping

## Core Rule

An ML idea is not feasible merely because its screens and model names are implementable. Lead with the evidence and data bottleneck before frontend/backend architecture.

## Data-First Gate

Define and verify:

1. prediction unit;
2. exact target claim;
3. observed label or explicit unsupervised objective;
4. features available in both training and product runtime;
5. time granularity;
6. represented population;
7. lawful access, license, privacy, and schedule;
8. leakage-safe evaluation split.

If an item is unresolved, label feasibility conditional.

## Evidence Shape → Method

| Evidence | Suitable approach | Honest wording |
|---|---|---|
| features plus valid outcome label | supervised classification/regression | dataset-defined outcome/risk group |
| repeated baseline per entity, no outcome | anomaly detection | different from usual pattern |
| expert thresholds, no training data | deterministic rule engine | rule-based attention score |
| synthetic records only | pipeline/UI demonstration | synthetic-data demonstration |
| text corpus, no reliable label | retrieval, summarization, exploratory NLP | not outcome prediction |

Model names do not repair missing evidence.

## Feature Compatibility

For every product input, map:

| Product field | Dataset variable | Same definition? | Same time unit? | Runtime collection path | Decision |
|---|---|---|---|---|---|

Reject or redesign unmapped fields. Do not row-wise merge unrelated surveys without legitimate linkage keys, compatible designs, and permission.

## Short Student Project

1. Inspect codebooks and variables before architecture.
2. Select one primary dataset and document rejected alternatives.
3. Start with an interpretable baseline.
4. Keep the core web product demonstrable without the optional model service.
5. Label synthetic data in code, UI, and presentation.
6. Evaluate confusion matrix, precision, recall, F1, and grouped/time leakage where relevant.
7. Scope the critical path to the developers who can reliably implement it.
8. Separate must-work, after-core, stretch, and future/remove features.

Load [references/student-capstone-feasibility-comparison.md](references/student-capstone-feasibility-comparison.md) when comparing multiple proposals.

## High-Risk Claims

For health, safety, fraud, abuse, or mortality topics:

- distinguish diagnosis, contemporaneous classification, future prediction, anomaly, and rules;
- do not rename an available proxy label as the desired outcome;
- exclude target-defining questionnaire components when claiming prediction from external factors;
- use non-diagnostic wording that matches evidence;
- state what uses real data, synthetic data, and future integration.

## Response Order

1. direct verdict;
2. hardest data/evidence constraint;
3. what the source can support;
4. what it cannot support;
5. honest MVP and claim rewrite;
6. architecture, roles, and stretch goals.

## Verification Checklist

- [ ] Unit, claim, label, features, granularity, population, and access are explicit.
- [ ] Every runtime feature maps to the training source.
- [ ] Leakage and split strategy were considered.
- [ ] Synthetic data is not used to claim real validity.
- [ ] Model output wording matches available evidence.
- [ ] Core demo survives optional AI failure.
