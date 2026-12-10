# Lesson 11: Simple Moving Averages

## Goal

Use rolling means as lagging trend estimates and inspect warm-up periods.

## Core workflow

1. State the hypothesis before inspecting performance.
2. Build a point-in-time input with explicit units and timestamps.
3. Delay the signal until a realistically tradable observation.
4. Compare gross and net results against a relevant benchmark.
5. Record limitations and one falsification test.

## Exercise

Implement a small experiment for this topic using a deterministic price series. Change one assumption at a time and explain why the result moves.

## Review questions

- Which information is available at the decision timestamp?
- Which costs or constraints could reverse the conclusion?
- What evidence would make you reject the hypothesis?
