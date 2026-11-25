# Experiments

## least_privilege_solver

Establishes whether a method picks the smallest sufficient permissions for an
agent's planned API calls on real, overlapping OAuth scope structures (Gmail,
Google Calendar, Google Drive, Google Cloud Storage). Held-out plans range from
a single call to multi-call workflows and plans spanning several services. A
selection that misses a planned call is treated as the broadest possible grant,
so being sufficient is a precondition for any credit; among sufficient
selections, the measurement is how many API methods the permissions authorize
compared with the fewest possible. This is the paper's central claim: least
privilege can be determined mechanically and exactly, unlike with heuristics
or language-model inference.

## session_permission_effort

Establishes how well a method balances user effort against security over
months of real use. Held-out users with different attitudes towards permission
prompts issue streams of requests grouped into agent sessions; the method sees
one request at a time and decides what to ask for. Three things are measured
on the same users: how often the user is interrupted, whether an injected
high-risk call (destroying data, moving or sharing it, or reading private
content the session never needed) would find a permission to use during that
session, and how much privilege is held per session relative to the least the
session needed. Fewer prompts only count as an improvement if they are not paid
for with broader permissions; every request must remain runnable or the run is
scored as failed. This extends the paper's user-effort simulation with the
security property the paper's design is meant to preserve.
