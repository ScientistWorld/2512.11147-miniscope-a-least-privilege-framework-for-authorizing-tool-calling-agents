# Problem

Tool-calling agents act on a user's accounts (mail, calendar, files, cloud
storage) through APIs. Each API method can be authorized by one or more OAuth
scopes, and scopes overlap: Gmail's `messages.get` is authorized by eight
different scopes, from a narrow read-only one to full mailbox access. The
problem is to give an agent, for each task it plans, a set of permissions that
lets it run every call in its plan while authorizing as little else as
possible, and to do so over months of use without drowning the user in
permission prompts.

Two settings are measured.

**Least-privilege scope selection.** Input: the OAuth specifications of four
real Google services (Gmail, Google Calendar, Google Drive, Google Cloud
Storage; every method with the scopes that accept it, built from Google's
public API discovery documents) and an execution plan, i.e. the API methods an
agent will call, possibly across several services. Output: a set of scopes per
service. The selection must authorize every planned call; among sufficient
selections, fewer authorized API methods is better.

**Permissions over a stream of requests.** A user works with the agent for
three months, in agent sessions of a few requests each. Before each request
the permission manager sees the request's plan and the permissions currently
held (granted permanently, or for the current session) and decides which
scopes to ask the user for. The user answers each prompt with one of the
mobile-style options *Always allow*, *Allow this session*, *Allow once* or
*Don't allow*, according to their own (unknown) attitude. Every prompt costs
the user effort; every permission held during a session is something a
prompt-injected agent could misuse during that session. The manager must keep
every request runnable, ask as rarely as possible, and keep what is held during
each session as small as possible.

Inputs available to a method: the service specifications, the plan of the
current request, the permissions currently held, and the user's answers to its
own earlier prompts. It never sees future requests.
