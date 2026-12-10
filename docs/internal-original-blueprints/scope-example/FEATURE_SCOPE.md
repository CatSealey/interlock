# Feature Scope

This document reflects the scope for the three MVP pages only: RBAC Orchestration, RLS and CLS Planner, and User Management.

## Assumptions

- The aim is to deliver a realistic pilot scope rather than the full long-term governance platform.
- The focus is on the core user journeys that matter most for early adoption.
- Delivery time assumes implementation, validation, and basic hardening rather than a polished enterprise rollout.

## Scope Summary

| Page | Core features in scope | Estimated delivery |
|---|---|---|
| RBAC Orchestration | Account role modeling, database role mapping, lifecycle provisioning, drift detection, auto-revoke guardrails | 12-16 days |
| RLS and CLS Planner | RLS policy design, CLS and masking workflows, tag-based DDM, policy review, coverage visibility | 10-14 days |
| User Management | User provisioning, offboarding, role assignment, identity and lifecycle workflow support | 6-8 days |
| Deployment and production-readiness hardening | Packaging, deployment refinement, environment configuration, observability, test coverage, security hardening, and rollout documentation | 4-7 days |
| Total |  | 32-45 days |

## Notes

Taken together, these three pages represent the most valuable near-term MVP scope. They provide the clearest path to a usable governance experience while remaining realistic for a focused delivery effort. The additional deployment and hardening estimate reflects the current maturity of the implementation, which still includes partial scaffolding, placeholder flows, and some operational gaps that would need to be addressed before production readiness.
