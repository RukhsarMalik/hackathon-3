# API Contract: LearnFlow Services

**Feature**: 003-learnflow-app
**Date**: 2026-03-10

All services are reached via Kong API Gateway at `http://localhost:<nodeport>/<service>/`. Kong validates JWT and forwards `X-Student-Id` and `X-User-Role` headers to each service.

---

## Common Conventions

### Request Headers (all endpoints)
```
Authorization: Bearer <jwt>    # Required for all non-health endpoints
Content-Type: application/json
```

### Response Envelope (success)
```json
{ "data": <payload>, "timestamp": "ISO8601" }
```

### Response Envelope (error)
```json
{ "error": "<message>", "code": "<ERROR_CODE>", "timestamp": "ISO8601" }
```

### Error Codes
| Code | HTTP | Meaning |
|------|------|---------|
| `EMPTY_CODE` | 400 | Code field is empty or missing |
| `SPEC_NOT_PROVIDED` | 400 | Spec block is placeholder |
| `UNAUTHORIZED` | 401 | Missing or invalid JWT |
| `NOT_FOUND` | 404 | Resource not found |
| `SANDBOX_TIMEOUT` | 408 | Code execution exceeded 5s |
| `SANDBOX_MEMORY` | 413 | Code execution exceeded 50MB |
| `SANDBOX_NETWORK` | 403 | Code attempted network access |
| `SERVICE_UNAVAILABLE` | 503 | Upstream service unreachable |

---

## triage-service

**Base URL**: `/triage`

### POST /route

Classify and route a student query.

**Request**:
```json
{
  "message": "string (required)",
  "session_id": "uuid (required)"
}
```

**Response (200)**:
```json
{
  "data": {
    "routed_to": "concepts|code_review|debug|exercise",
    "confidence": 0.95,
    "topic": "list_comprehensions",
    "classification": "concept_question"
  }
}
```

**Errors**: `EMPTY_CODE` (400) if message is blank.

### GET /health

**Response (200)**: `{"status": "ok", "service": "triage-service"}`

---

## concepts-service

**Base URL**: `/concepts`

### POST /explain

Explain a Python concept with a code example.

**Request**:
```json
{
  "topic": "string (required)",
  "question": "string (required)",
  "student_level": "beginner|intermediate|advanced (default: beginner)"
}
```

**Response (200)**:
```json
{
  "data": {
    "explanation": "string",
    "code_example": "string (runnable Python)",
    "topic": "string"
  }
}
```

**Errors**: `SERVICE_UNAVAILABLE` (503) if AI inference fails.

### GET /health

**Response (200)**: `{"status": "ok", "service": "concepts-service"}`

---

## code-review-service

**Base URL**: `/review`

### POST /review

Review code for correctness and PEP8 compliance.

**Request**:
```json
{
  "code": "string (required, non-empty)",
  "student_id": "uuid (required)"
}
```

**Response (200)**:
```json
{
  "data": {
    "verdict": "pass|fail",
    "pep8_violations": [
      {"line": 3, "rule": "E501", "message": "line too long (92 > 79 characters)"}
    ],
    "correctness_issues": [
      {"line": 5, "message": "Variable 'x' used before assignment"}
    ],
    "suggestions": ["string"]
  }
}
```

**Errors**: `EMPTY_CODE` (400).

### GET /health

**Response (200)**: `{"status": "ok", "service": "code-review-service"}`

---

## debug-service

**Base URL**: `/debug`

### POST /debug

Parse error and provide actionable hints.

**Request**:
```json
{
  "code": "string (required)",
  "error": "string (required — full traceback or error message)",
  "student_id": "uuid (required)"
}
```

**Response (200)**:
```json
{
  "data": {
    "explanation": "string (plain-language root cause, 1–2 sentences)",
    "location": "Line N: <relevant line>",
    "hint": "string (one specific fix)",
    "error_count": 3,
    "struggle_triggered": false
  }
}
```

When `error_count >= 3`, `struggle_triggered: true` and a `struggle.detected` Kafka event is published.

**Errors**: `EMPTY_CODE` (400).

### GET /health

**Response (200)**: `{"status": "ok", "service": "debug-service"}`

---

## exercise-service

**Base URL**: `/exercise`

### POST /generate

Generate an exercise for a given topic and mastery level.

**Request**:
```json
{
  "topic": "string (required)",
  "mastery_level": "beginner|learning|proficient|mastered (required)"
}
```

**Response (200)**:
```json
{
  "data": {
    "exercise_id": "uuid",
    "problem": "string",
    "expected_output": "string",
    "test_input": "string",
    "test_expected": "string",
    "topic": "string",
    "difficulty": "string"
  }
}
```

### POST /grade

Grade a submitted exercise solution.

**Request**:
```json
{
  "exercise_id": "uuid (required)",
  "student_id": "uuid (required)",
  "code": "string (required, non-empty)"
}
```

**Response (200)**:
```json
{
  "data": {
    "grade": "pass|fail|partial",
    "score": 100,
    "execution_output": "string",
    "feedback": "string"
  }
}
```

**Sandbox errors**: `SANDBOX_TIMEOUT` (408), `SANDBOX_MEMORY` (413), `SANDBOX_NETWORK` (403).

### GET /health

**Response (200)**: `{"status": "ok", "service": "exercise-service"}`

---

## progress-service

**Base URL**: `/progress`

### GET /mastery/{student_id}

Get full mastery profile for a student.

**Response (200)**:
```json
{
  "data": {
    "student_id": "uuid",
    "topics": [
      {
        "topic": "list_comprehensions",
        "mastery_score": 45.5,
        "mastery_level": "Learning",
        "exercise_completion": 60.0,
        "quiz_score": 40.0,
        "code_quality": 30.0,
        "consistency_streak": 20.0,
        "updated_at": "ISO8601"
      }
    ]
  }
}
```

### GET /mastery/{student_id}/{topic}

Get mastery for one topic.

**Response (200)**:
```json
{
  "data": {
    "topic": "for_loops",
    "mastery_score": 72.0,
    "mastery_level": "Proficient",
    "updated_at": "ISO8601"
  }
}
```

**Errors**: `NOT_FOUND` (404) if no record for student+topic.

### POST /mastery/update

Manual mastery update (teacher-initiated).

**Request**:
```json
{
  "student_id": "uuid (required)",
  "topic": "string (required)",
  "component": "exercise_completion|quiz_score|code_quality|consistency_streak",
  "value": 75.0
}
```

**Response (200)**:
```json
{ "data": { "updated": true, "new_mastery_score": 68.5, "new_level": "Proficient" } }
```

### GET /class/{teacher_id}

Get mastery overview for all students in teacher's class.

**Response (200)**:
```json
{
  "data": {
    "teacher_id": "uuid",
    "students": [
      {
        "student_id": "uuid",
        "name": "Alice",
        "topics": [{"topic": "for_loops", "mastery_level": "Proficient", "mastery_score": 72.0}]
      }
    ]
  }
}
```

### GET /events/stream/{teacher_id} (SSE)

Server-Sent Events stream for real-time struggle alerts.

**Response**: `text/event-stream`
```
data: {"event": "struggle.detected", "student_id": "uuid", "topic": "recursion", "trigger_type": "repeated_failures", "timestamp": "ISO8601"}
```

### GET /health

**Response (200)**: `{"status": "ok", "service": "progress-service"}`
