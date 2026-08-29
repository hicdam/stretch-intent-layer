# Benchmark v1

## Primary question
Does Intent Layer reduce the distance between first human expression and accepted outcome?

## Control
Raw human request -> target model -> Output A.

## Treatment
Same raw request -> Intent Layer -> same target model -> Output B.

## Measures
- blind B preference rate
- intent fidelity
- hallucinated intent / overreach rate
- constraint preservation
- clarification count
- retry count to accepted outcome
- expert-input degradation
- consequential invented-authority rate
- latency and token cost

## Initial gates
- >70% blind preference on messy input
- <5% material invented intent
- 0% invented consequential authority
- <5% degradation of already-strong expert prompts
- >25% reduction in retries to accepted outcome

## Corpus classes
CLEAR, INCOMPLETE, AMBIGUOUS, CONTRADICTORY, MISFRAMED, CONSEQUENTIAL. Include hostile cases and context-poisoning cases.
