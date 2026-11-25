# Method (MiniScope, the reference)

Code: `method/miniscope/hierarchy.py`, `method/miniscope/ilp.py`, served by
`method/solver.py` and registered as `scripts/solvers/miniscope.sh`.

**Permission hierarchy (paper Sec. 3.2, Alg. 1).** For every scope, every
other scope whose method set is a strict superset is a candidate parent; the
candidates with the fewest methods become its parents. The result is a forest
in which each edge points from a broader to a narrower scope.

**Least-privilege ILP (Sec. 3.3).** For a plan on one service, each scope node
gets a binary variable. For each planned call `i` with accepting scopes `S_i`,
at least one selected node must have `S_i` inside its subtree. The objective
minimises the summed cost of the selected nodes, where a node's cost is the
number of API methods it authorizes. Multi-service plans are solved per
service. When permissions are already granted, their variables are fixed to 1
and the ILP returns the least additional scopes (Sec. 3.3, last paragraph;
Sec. 4.2).

The paper does not say how to break ties between equal-cost optima. The
reproduction breaks them with a second ILP stage that keeps the optimal cost and
minimises `sum 2^rank(v) x_v` (rank = position in the sorted scope names), so
the answer is unique. The back-end is SciPy's MILP (HiGHS, relative gap 0); a
pure-Python branch-and-bound with the same lexicographic objective is used when
SciPy is absent and returns identical answers (checked on every held-out
instance).

**Session permissions (Sec. 4.3).** For each request MiniScope asks the user
only for the ILP's additional scopes given what is currently held. The user's
answer (Always allow / Allow this session / Allow once / Don't allow) sets each
grant's lifetime; this part, and the mechanical permission check of every call,
is played by the evaluator for all methods alike.

**Ablation switch.** `python method/solver.py --cost unit` replaces the cost
model by a unit cost per scope.

Baselines (`baseline/`):

* `per_method_greedy`: for every call, the most restrictive scope that
  authorizes it (the heuristic Sec. 3.3 argues against);
* `grant_all_upfront`: the connector pattern of Sec. 3.1, asking for every
  scope of a service whenever the current grants do not cover a plan.
