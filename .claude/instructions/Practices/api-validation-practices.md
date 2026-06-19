# API Validation Practices

## 1. OpenAPI Contract Validation Checklist

**Endpoints:**
- [ ] All endpoints documented
- [ ] Correct HTTP methods
- [ ] Resource naming conventions (plural nouns, kebab-case)
- [ ] Path/query parameters documented

**Responses:**
- [ ] All status codes documented (200, 201, 400, 401, 403, 404, 500)
- [ ] Response schemas defined
- [ ] Error responses documented
- [ ] Content-Type specified

**Request Bodies:**
- [ ] Schema defined for POST/PUT
- [ ] Required fields marked
- [ ] Validation rules (min, max, pattern)
- [ ] Examples provided

**Security:**
- [ ] Authentication documented
- [ ] Authorization requirements specified
- [ ] Security schemes defined

---

## 2. Test Cases Format (Given/When/Then)

```gherkin
Scenario: [Action]
  Given [precondition]
  When [action]
  Then [expected status code]
  And [expected response content]
  And [side effects]
```

---

## 3. Contract Gap Severity

- 🔴 CRITICAL: Missing 401/403 responses, validation rules not in schema
- 🟡 WARNING: Undefined error schemas, missing examples
- 🔵 SUGGESTION: Inconsistent naming conventions

---

## 4. Edge Cases to Test

**Boundary Conditions:**
- Empty strings, null values
- Missing required fields
- Extra fields (mass assignment)
- Very long strings (1000+ chars)
- Special characters, XSS attempts
- Integer boundaries (0, -1, MAX_INT)
- Invalid formats

**HTTP Methods:**
- Valid methods work
- Invalid methods return 405

---

## 5. Pagination Validation

**Test:**
- page=1&limit=10: First page
- page=2: Next page
- page=999: Empty array, 200 OK (not 404)
- limit=0: 400 Bad Request
- limit > max: 400 Bad Request

---

## 6. Security Tests

**Authentication:**
- Missing Authorization header: 401
- Invalid token: 401
- Expired token: 401

**Authorization:**
- Access other user data: 403
- Admin access: 200
- Mass assignment attempts: 400 or ignored

---

## 7. Versioning Tests

- Both versions work
- Schemas match respective OpenAPI specs
- Old version stable after new release

---

## 8. Defect Report Template

```markdown
## Defect: [Title]
**Contract:** [Expected from OpenAPI]
**Actual:** [Request, response status, body]
**Expected:** [Correct response]
**Reproduce:** [Steps]
**Severity:** [Critical/High/Medium/Low]
```

---

## 9. Pre-Sign-Off Checklist

- [ ] All endpoints tested via Swagger UI
- [ ] Happy paths work
- [ ] Error paths return correct status codes
- [ ] Request validation (400)
- [ ] Authentication/authorization (401/403)
- [ ] Schemas match OpenAPI
- [ ] Pagination works
- [ ] Edge cases tested
- [ ] No sensitive data in errors
- [ ] Performance acceptable (<500ms simple GETs)

**Documentation:**
- [ ] Endpoints have summary/description
- [ ] All parameters documented
- [ ] All response codes documented
- [ ] Request/response examples provided
- [ ] Security requirements clear

---

## Validation Rules

1. Contract is source of truth
2. Implementation must match contract
3. Test error paths, not just happy paths
4. Flag discrepancies with reproduction steps
5. Use Swagger UI for primary testing
