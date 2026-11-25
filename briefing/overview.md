# Overview

MiniScope (Zhu et al., 2025) confines tool-calling agents by computing the
least permissions an execution plan needs: it rebuilds a hierarchy over a
service's OAuth scopes, solves an integer linear program for the cheapest
sufficient scope set, and asks the user, mobile-style, only for permissions
not yet held.

This gym rebuilds the paper's setting on the real OAuth specifications of the
four Google services the paper evaluates (Gmail 79 methods / 26 scopes,
Calendar 38 / 18, Drive 64 / 10, Cloud Storage 86 / 5; from Google's public
API discovery documents). Methods are permission managers queried online
through a JSON-line protocol. Two experiments are scored on held-out data:

* `least_privilege_solver`: minimality of the scopes chosen for single-method,
  multi-method and multi-application plans (paper Fig. 6, Tab. 2);
* `session_permission_effort`: three months of requests per user replayed one
  request at a time with simulated users, measuring prompts per request
  against injected-call blocking and the privilege held per session (paper
  Fig. 8, plus the security side the design is meant to preserve).

Reference on the hidden test: least-privilege rate 0.969 (the paper's
summed-cost ILP is not always minimal in authorized methods), confirmation
rate 0.377, attack block rate 0.672, session exposure ratio 2.47. The greedy
per-method heuristic reaches 0.848 least-privilege rate; asking for everything
up front cuts prompts to 0.297 but blocks only 0.175 of injected calls.
