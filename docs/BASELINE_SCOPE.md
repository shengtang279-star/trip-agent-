# Baseline Scope

Updated: 2026-06-04

## 1. Why This File Exists

This file defines what the copied baseline in the refactor workspace means.

It is not yet the "new architecture".
It is the current project capability moved into a safe parallel workspace.

---

## 2. Baseline Meaning

At this stage:

- `backend` is a copied backend baseline
- `frontend` is a copied frontend baseline
- `docs/legacy-project` contains old project reference docs

This baseline exists to support:

- behavior comparison
- incremental cleanup
- module-by-module refactor

It does not mean the code is already normalized.

---

## 3. What Refactor Starts From

The refactor will start from:

- current behavior preserved
- workspace separated
- runtime assumptions documented
- regression protection defined

Only after this point should real code cleanup begin.

---

## 4. Immediate Next Refactor Target

The first real refactor target after baseline setup is:

- configuration standardization

Reason:

- it reduces production risk immediately
- it touches many modules but with relatively controlled behavior impact
- it creates the foundation for later DB, logging, deployment, and testing work
