---
name: rewriting-developer-job-self-introductions
description: "Use when a new or junior developer has an existing resume/self-introduction that is too long, personality-heavy, generic, weakly evidenced, or unclear about technical/project contribution."
metadata:
  author: "Repository owner"
  version: "1.0.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "job-application, self-introduction, resume, evidence, junior-developer"
---

# Rewriting Developer Job Self-Introductions

## Overview
Rebuild an existing new-developer self-introduction from evidence instead of polishing prose. Default output is approximately one PDF page under the four-section contract.

**REQUIRED REFERENCES:** Before diagnosis or drafting, read `references/intake-and-evidence.md`, `references/four-section-contract.md`, and `references/verification-core.md`.

## When to Use
Use for an existing new/junior developer resume or self-introduction that needs job-application restructuring. Out of scope: **특정 회사 맞춤 지원동기**, **회사 분석**, **면접** preparation, site-specific **플랫폼 UI** rules, and creating a self-introduction from a **빈 상태**.

## State Model
`INTAKE → GAP_FILL → DIAGNOSIS → APPROVAL_REQUIRED → RUNNING → VERIFYING → RELEASED`

## INTAKE
Ask for the current resume first using the intake reference's user-facing request. Supporting portfolio/project/GitHub/education/certification material is optional. Read the entire resume, not only the current self-introduction.

## GAP_FILL
Identify facts needed for the four sections. When a gap matters, ask whether supporting material exists first. Only if it does not, collect the missing fact with focused questions. Never invent facts or convert team-wide work into personal ownership.

## DIAGNOSIS
Before final drafting, show: core problems, four-section revision direction, must-keep evidence, content to cut/reduce, risky claims, and the length strategy. Do not provide the final four-section draft yet.

## APPROVAL_REQUIRED
End the diagnosis with:

**사전 분석과 수정 방향이 모두 확정되었습니다.**

**이대로 최종 자기소개서 제작을 시작할까요?**

Pure approvals such as `응`, `좋아`, `진행해`, `해줘`, `그래` enter RUNNING. If the approval-like message also contains a **새 조건**, correction, new fact, or scope change, return to DIAGNOSIS, incorporate it, and present the **승인** gate **다시**. Mixed-content approval is not final approval.

## RUNNING
After approval, finish autonomously. Do not ask **중간 질문**, request **중간 승인**, or stop with `계속할까요?` / `이 문장을 넣을까요?`.

Resolve non-blocking ambiguity **보수적으로** using existing evidence: narrow a claim, omit a weak claim, or choose safer wording. Continue through the complete four-section draft. Only a technically fatal blocker that makes result generation impossible may stop RUNNING.

## VERIFYING
Apply the entire Verification Core. Any correction invalidates the previous PASS. Re-run affected checks and then the entire document from the beginning. Continue automatic correction and re-verification until the convergence condition is met.

## RELEASED
Only after convergence, state:

**최종 검증이 완료되었습니다.**

Briefly report that facts, job relevance, section roles, claim strength, duplication, logic, prose, and length were re-verified. Then provide the complete **최종 복붙용 자기소개서** in this order:
1. 습득기술 및 직무관련 역량
2. 내가 잘할 수 있는 일
3. 성장과정
4. 회사 업무에 대한 자세 및 포부

## Red Flags
- Final draft before approval
- Team-wide stack rewritten as personal ownership
- Invented role, metric, award, date, or outcome
- Strong evidence weakened into vague “understanding” language
- Job evidence cut before repetition or low-value history
- RUNNING interrupted for preference questions
- PASS declared after a correction without a full re-read
