---
name: aws-architecture-interview-drawio
description: Use when a user wants to document, validate, visualize, or create a draw.io/diagrams.net diagram for an AWS architecture and the actual infrastructure facts need to be collected or verified.
metadata:
  author: "Repository owner"
  version: "1.1.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "aws, architecture, interview, drawio, diagrams.net"
---

# AWS Architecture Interview and draw.io

## Overview

Create diagrams from verified project facts, not generic AWS best practices. Collect information efficiently: first let the user describe everything they already know, then ask only for missing structural facts in grouped follow-up questions.

**REQUIRED REFERENCE:** Read [references/aws-architecture-interview-drawio.md](references/aws-architecture-interview-drawio.md) before interviewing or generating.

## Core Workflow

1. Detect AWS architecture intent; no magic trigger phrase is required.
2. Start with an **initial infrastructure inventory**. Ask the user to explain everything they know in one response and show the compact checklist from [references/aws-architecture-interview-drawio.md](references/aws-architecture-interview-drawio.md) so they can answer free-form or by number.
3. Extract and normalize facts from the user's answer, pasted docs, screenshots, IaC, deployment configs, Docker files, and application configs when available.
4. Track each relevant fact as `확정`, `미확인`, or `미사용`.
5. **Do not ask again for facts already established.**
6. Run gap analysis. Ask remaining important questions **in a grouped batch**, normally 3–10 related items. Use a single-question turn only when exactly one blocking ambiguity remains.
7. If the user does not know, give concise verification paths for the unknown items. Never guess structural facts.
8. If an answer conflicts with AWS semantics, explain the conflict and clarify the intended meaning instead of silently correcting it.
9. Separate **Runtime / Data Flow** from **Configuration / Association** relationships.
10. When core facts are complete, present `제가 이해한 최종 AWS 구조` as the Source of Truth.
11. **Hard gate:** do not generate `.drawio` before explicit approval of that summary.
12. After approval, validate logical placement and generate editable native `.drawio`/mxGraph XML.
13. Re-open/parse and validate the result before claiming completion.
14. Deliver the file and explain diagrams.net opening steps: `File → Open From → Device`.

## Hard Rules

- Never invent Private Subnet, NAT Gateway, RDS, CloudFront, ECS/EKS, Auto Scaling, VPC Endpoint, WAF, or other services.
- Never move S3 inside EC2/Subnet/VPC for visual convenience.
- Never treat Route 53 as an HTTP runtime proxy.
- Never place ACM as an application inside EC2/Subnet/VPC.
- Never replace an EC2-hosted database with RDS.
- Never merge Runtime and Configuration semantics into one connector style.
- Never claim a file exists when file creation is unavailable.

## Quick Reference

| Situation | Action |
|---|---|
| First turn | Free-form infrastructure inventory + visible checklist |
| User gives long answer | Extract facts first; do not interrogate from the beginning |
| Several gaps remain | Ask 3–10 related missing items together |
| One blocking ambiguity remains | Ask one focused question |
| User does not know | Give exact verification path for those unknowns |
| Facts conflict | Surface conflict and resolve it |
| Core facts complete | Present Source of Truth summary |
| Summary approved | Validate, generate, re-validate, hand off |

## Red Flags

Stop and correct course if you are about to re-ask known information, force the user through every checklist item, ask dozens of tiny turns, fill a gap with “typical AWS,” skip approval, or declare success without parsing and validating the generated file.
