# Event Contract: LearnFlow Kafka Topics

**Feature**: 003-learnflow-app
**Date**: 2026-03-10

All events are published/consumed via Dapr pub/sub using the `kafka-pubsub` component. Events use JSON encoding. Partition key is `student_id` for all student-related events.

---

## Topic Namespace Convention

```
<domain>.<event-type>
```

Domains: `learning`, `code`, `exercise`, `struggle`

---

## learning.query.received

**Publisher**: Frontend (via Kong → triage-service)
**Subscriber**: triage-service

```json
{
  "event": "learning.query.received",
  "student_id": "uuid",
  "session_id": "uuid",
  "message": "How do I use list comprehensions?",
  "timestamp": "ISO8601"
}
```

**Validation**: `message` non-empty; `student_id` valid UUID.

---

## learning.concept.requested

**Publisher**: triage-service
**Subscriber**: concepts-service

```json
{
  "event": "learning.concept.requested",
  "student_id": "uuid",
  "topic": "list_comprehensions",
  "student_level": "beginner|intermediate|advanced",
  "original_message": "string",
  "session_id": "uuid",
  "timestamp": "ISO8601"
}
```

---

## learning.concept.delivered

**Publisher**: concepts-service
**Subscriber**: frontend (via SSE or response callback)

```json
{
  "event": "learning.concept.delivered",
  "student_id": "uuid",
  "session_id": "uuid",
  "topic": "string",
  "explanation": "string",
  "code_example": "string",
  "timestamp": "ISO8601"
}
```

---

## learning.mastery.updated

**Publisher**: progress-service
**Subscriber**: frontend (SSE stream), teacher dashboard

```json
{
  "event": "learning.mastery.updated",
  "student_id": "uuid",
  "topic": "list_comprehensions",
  "previous_score": 25.0,
  "new_score": 45.5,
  "previous_level": "Beginner",
  "new_level": "Learning",
  "timestamp": "ISO8601"
}
```

---

## code.review.requested

**Publisher**: triage-service
**Subscriber**: code-review-service

```json
{
  "event": "code.review.requested",
  "student_id": "uuid",
  "submission_id": "uuid",
  "code": "string",
  "session_id": "uuid",
  "timestamp": "ISO8601"
}
```

---

## code.review.completed

**Publisher**: code-review-service
**Subscriber**: progress-service (updates code_quality component)

```json
{
  "event": "code.review.completed",
  "student_id": "uuid",
  "submission_id": "uuid",
  "verdict": "pass|fail",
  "pep8_score": 85.0,
  "correctness_score": 90.0,
  "topic": "string",
  "timestamp": "ISO8601"
}
```

---

## code.debug.requested

**Publisher**: triage-service
**Subscriber**: debug-service

```json
{
  "event": "code.debug.requested",
  "student_id": "uuid",
  "code": "string",
  "error": "string",
  "error_count": 1,
  "session_id": "uuid",
  "timestamp": "ISO8601"
}
```

---

## code.debug.completed

**Publisher**: debug-service
**Subscriber**: frontend (response callback)

```json
{
  "event": "code.debug.completed",
  "student_id": "uuid",
  "explanation": "string",
  "location": "string",
  "hint": "string",
  "error_count": 3,
  "timestamp": "ISO8601"
}
```

---

## exercise.generation.requested

**Publisher**: triage-service
**Subscriber**: exercise-service

```json
{
  "event": "exercise.generation.requested",
  "student_id": "uuid",
  "topic": "string",
  "mastery_level": "beginner|learning|proficient|mastered",
  "session_id": "uuid",
  "timestamp": "ISO8601"
}
```

---

## exercise.generated

**Publisher**: exercise-service
**Subscriber**: frontend

```json
{
  "event": "exercise.generated",
  "student_id": "uuid",
  "exercise_id": "uuid",
  "topic": "string",
  "difficulty": "string",
  "timestamp": "ISO8601"
}
```

---

## exercise.completed

**Publisher**: exercise-service (after grading)
**Subscriber**: progress-service

```json
{
  "event": "exercise.completed",
  "student_id": "uuid",
  "exercise_id": "uuid",
  "topic": "string",
  "grade": "pass|fail|partial",
  "score": 100,
  "timestamp": "ISO8601"
}
```

---

## exercise.failed

**Publisher**: exercise-service
**Subscriber**: progress-service, debug-service (failure context)

```json
{
  "event": "exercise.failed",
  "student_id": "uuid",
  "exercise_id": "uuid",
  "topic": "string",
  "error": "string",
  "failure_count": 2,
  "timestamp": "ISO8601"
}
```

---

## struggle.detected

**Publisher**: debug-service, exercise-service, progress-service
**Subscriber**: progress-service (store), frontend (SSE → teacher dashboard)

```json
{
  "event": "struggle.detected",
  "student_id": "uuid",
  "topic": "string",
  "trigger_type": "repeated_failures|timeout|quiz_failure|explicit_signal|consecutive_failures",
  "trigger_detail": "string (human-readable description)",
  "timestamp": "ISO8601",
  "resolved": false
}
```

**Trigger thresholds**:
| trigger_type | Published when |
|---|---|
| `repeated_failures` | Same error type 3+ times for student+topic |
| `timeout` | Student inactive on same problem > 10 minutes |
| `quiz_failure` | Quiz score < 50% |
| `explicit_signal` | Message contains "I don't understand" or "I'm stuck" |
| `consecutive_failures` | 5+ consecutive failed code executions |
