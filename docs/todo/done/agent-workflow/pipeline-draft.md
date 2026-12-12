# Snap Pipeline
Extend the Agent setup for agentic development. It should enable an LLM to solve a todo on its own. With defined quality gates to approve.

## Steps
**Input**
*Automatic*
==commit==

- **Pick todo**
- *gather context,* **ask questions**
- *create branch + worktree*
- *create todo*
- *review and improve todo*
- **approve todo** ==c1==
- *create plan*
- *review and improve*
- **approve plan** ==c2==
- *implement* ==c3-X==
- *review*
- *fix findings* ==cX-Y==
- **present**
- *convert plan into docs*
- **approve** ==cZ==
- *cleanup git*


Picking topic by given param (criteria or id) from todo or idea list
