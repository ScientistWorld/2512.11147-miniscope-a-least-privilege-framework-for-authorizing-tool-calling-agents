# Research Direction

Improve least-privilege authorization for tool-calling agents: choose
permissions that let an agent's plans run while authorizing as little as
possible, and decide when to ask the user so that fewer prompts are not bought
with broader standing permissions.

Promising, valid directions:

- privilege measures closer to real exposure than per-scope method counts
  (the paper treats its cost model as replaceable);
- modelling each user's habits and attitude from their answers and history, to
  ask for what a session will need when the user is prompted anyway, without
  holding what it will not need;
- choosing among equivalent covers the ones whose grants a cautious user is
  willing to keep, so that later requests need no prompt;
- learning request patterns from the visible train users.

Invalid "improvements": asking for everything up front or for broad scopes
to avoid prompts (the security metrics are weighted as much as effort), leaving
requests unauthorized, reading the hidden test or its generator, editing the
evaluator or its data, or writing score files by hand.
