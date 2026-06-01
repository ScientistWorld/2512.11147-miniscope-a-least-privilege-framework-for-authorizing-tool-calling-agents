# Overview

MiniScope is a least-privilege authorization framework for tool-calling agents. It reconstructs permission hierarchies from OAuth scope mappings, uses an ILP solver to choose the minimum permissions for an agent execution plan, and checks every tool call against the approved session permissions.

This reproduction implements those computational steps on compact OAuth-like mail and calendar specifications, including single-application and cross-application task plans. It evaluates minimality, a greedy permission-selection baseline, user confirmation effort, and blocking of unauthorized tool calls.
