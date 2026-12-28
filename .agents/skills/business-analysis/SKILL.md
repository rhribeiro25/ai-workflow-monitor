---
name: business-analysis
description: Translate discovery inputs into business rules, decision tables and traceable scenarios. Use when requirements conflict or behavior depends on an actor, state or exception.
---

# Business analysis

- Identify actors, triggers, preconditions, normal flows, alternate flows, exceptions, state changes, and externally visible outcomes.
- Express each rule with a stable ID and link it to acceptance criteria and tests.
- Distinguish facts, assumptions, inferred behavior, and unresolved questions.
- Challenge contradictions and untestable language with concrete examples.
- Preserve the Product Owner's authority over value, priority, scope, and final acceptance.
- Produce concise analysis that can be consumed without the entire conversation history.

When two interpretations lead to different outcomes, give the smallest example that distinguishes them and identify the decision owner. For stateful events, test duplicate, late and unauthorized inputs against the same starting state. Distinguish missing measurements from measured zero.

Return each rule with its source location, actor, precondition, observable result, and acceptance example. Flag rules without scenarios and scenarios without a supporting rule. Hand unresolved choices to the Product Owner with the affected scope.

