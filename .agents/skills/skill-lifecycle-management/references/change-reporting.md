# Skill Change Reporting

Mere use of a Skill does not require a report. State-changing operations must never be silent.

## Required Fields

- operation;
- Skill name;
- changed paths;
- reason;
- validation result;
- replacement or recovery path when relevant.

## Formats

### Create

```text
✅ Skill 생성: `<name>`
- 경로: `<path>`
- 목적: <reason>
- 검증: <result>
```

### Update

```text
🛠️ Skill 수정: `<name>`
- 변경: <summary>
- 파일: <paths>
- 검증: <result>
```

### Merge

```text
🔀 Skill 통합: `<old>` → `<owner>`
- 이유: <reason>
- 기존 Skill: <archive/delete state>
- 검증: <references and routing result>
```

### Archive or Restore

```text
📦 Skill 보관: `<name>`
- 이전: `<old path>`
- 이후: `<new path>`
- 이유: <reason>
- 복원: <recovery method>
```

```text
♻️ Skill 복원: `<name>`
- 이전: `<archive path>`
- 이후: `<active path>`
- 검증: <result>
```

### Backup Decision and Cleanup

After successful final validation, ask with the exact backup rather than a broad cleanup request:

```text
💾 Skill 백업 처리 확인: `<name>`
- 백업: `<exact backup path>`
- 보호 범위: <files or operation>
- 검증: <successful final validation>
- 다른 복구 수단: <Git/archive/none>
- 선택 필요: 유지 또는 이 백업만 삭제
```

After explicit deletion approval:

```text
🧹 Skill 백업 삭제: `<name>`
- 승인: <exact user approval>
- 삭제: `<exact backup path>`
- 검증: <absence check>
```

### Delete

```text
🗑️ Skill 삭제: `<name>`
- 승인: <approval>
- 삭제 범위: <exact paths>
- 대체/복구: <replacement or backup>
- 검증: <result>
```

### Failure

```text
❌ Skill 작업 실패: `<name>`
- 작업: <operation>
- 실패 지점: <step>
- 현재 상태: <what changed or remained>
```
