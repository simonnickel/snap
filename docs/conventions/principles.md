# Principles

What to weigh when a design decision is not obvious.

- Keep it simple: Prefer the least complex result, even if it takes more work to get there.
- Stay close to the system: Avoid custom patterns or frameworks.
- Locality, Separation, Independence, Black Box: Prevent dependencies between modules / features / sections.
- Maintainability: Avoid solutions that create future work.
- Do not let it dry out: While DRY ("don't repeat yourself") is great, it is often misunderstood as "don't repeat code". It should be "don't repeat logic" instead.
- Explicit over implicit: Do not hide the details.


## Dependencies

Avoid external dependencies. This is a guideline, not a rule. The closer to the core, the more significant it becomes.

1. Try a simpler solution that works out of the box.
2. If worth it, try to reimplement. Book the effort as learning.
3. If using something external, try to wrap it for easy replacement.
