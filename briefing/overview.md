# Overview

- **Paper ID:** <!-- e.g. 1706.03762 -->
- **Title:** <!-- e.g. Attention Is All You Need -->
- **Domain:** <!-- e.g. Computer Vision / Object Detection -->
- **TL;DR:** <!-- One sentence: what this paper does and why it matters -->

## Short Summary

<!-- 3-5 sentences covering the problem, approach, and main findings -->

## Key Results

<!-- 2-3 bullet points: main findings or numbers in bullet points -->
# Overview

MiniScope is a least-privilege authorization framework for tool-calling agents. It reconstructs permission hierarchies from OAuth scope mappings, uses an ILP solver to choose the minimum permissions for an agent execution plan, and checks every tool call against the approved session permissions.

This reproduction implements those computational steps on compact OAuth-like mail and calendar specifications. It evaluates minimality, user confirmation effort, and blocking of unauthorized tool calls.
