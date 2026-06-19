# Code Review Practices

## 1. Review Scope

**Review:**
- Correctness (edge cases handled)
- Clarity (intent obvious)
- Maintainability (easy to modify)
- Security (vulnerabilities)
- Test quality (behavior verified)

**Don't Review:**
- Style issues (linter handles)
- Personal preferences
- Out-of-scope refactorings
- Already-decided technology choices

---

## 2. Finding Severity Levels

**Format:** Always prefix with severity emoji + label

### 🔴 CRITICAL (Blocks merge)
- Security vulnerabilities (SQL injection, XSS, hardcoded secrets)
- Data corruption/loss scenarios
- Race conditions, deadlocks
- Breaking API contracts
- Missing critical error handling
- Production outage risks

### 🟡 WARNING (Should fix)
- SOLID violations reducing maintainability
- Missing tests for important behavior
- Performance issues (N+1 queries, unbounded loops)
- Error handling swallowing information
- Resource leaks (unclosed connections/files)
- Misleading naming

### 🔵 SUGGESTION (Optional)
- Minor duplication reduction
- Extract magic numbers to constants
- Simplify complex logic
- Add helpful comments
- Improve variable naming

---

## 3. Naming Rules

**Functions:**
- Reveal intent
- No abbreviations (`user_count` not `usr_cnt`)
- Verbs: `calculate`, `validate`, `fetch`, `process`
- Booleans: `is_valid`, `has_permission`, `can_access`

**Variables:**
- Descriptive names
- No single letters (except loop counters `i`, `j`, `k`)
- Context-specific: `retry_count` not `count`

---

## 4. Function Design

**Rules:**
- Max 20 lines per function
- Max 5 parameters (use data object if more)
- Single responsibility per function
- No side effects in query functions

```java
// ❌ getUser() modifies state
// ✅ getUser() queries only, recordAccess() modifies
```

---

## 5. Error Handling

**Never Swallow Exceptions:**
```python
# ❌ except Exception: pass
# ✅ except Exception as e: logger.exception(...); raise
```

**Catch Specific Exceptions:**
```python
# ❌ except Exception:
# ✅ except NotFoundError: / except DatabaseError:
```

**Specific Error Messages:**
```python
# ❌ ValueError("Invalid input")
# ✅ ValueError(f"Email '{email}' invalid: missing @ symbol")
```

---

## 6. SOLID Principles

**Single Responsibility (SRP):**
- One class/function = one reason to change

**Dependency Inversion (DIP):**
- Depend on abstractions, inject dependencies
```python
# ❌ self.db = PostgresDatabase()
# ✅ def __init__(self, repository: OrderRepository)
```

---

## 7. Code Duplication (DRY)

Extract common logic unless it creates more complexity.

---

## 8. Magic Numbers/Strings

Extract to named constants:
```python
# ❌ if user.age > 18:
# ✅ MINIMUM_AGE = 18; if user.age > MINIMUM_AGE:
```

---

## 9. Comments

**DO comment:**
- Why (not what/how)
- Complex algorithms (explain approach)
- Workarounds (explain reason)
- Public API documentation

**DON'T comment:**
- Obvious code
- What code does (self-explanatory)
- Outdated information

---

## 10. Test Quality

**Test behavior, not implementation**
**Naming:** `test_<what>_<condition>_<expected>`
**One focus per test**
**AAA Pattern:** Arrange → Act → Assert

---

## 11. Security Checklist

### 🔴 CRITICAL
- [ ] SQL Injection (parameterized queries?)
- [ ] XSS (outputs escaped?)
- [ ] Hardcoded secrets (API keys, passwords in code?)
- [ ] Authentication bypass
- [ ] Authorization failures
- [ ] Mass assignment (can users set `is_admin`?)
- [ ] Path traversal (`../` in paths?)
- [ ] Command injection (shell commands from user input?)

### 🟡 WARNING
- [ ] Weak password requirements
- [ ] Missing rate limiting
- [ ] Insecure direct object references (IDs without auth checks?)
- [ ] Missing HTTPS
- [ ] Logging sensitive data (passwords, tokens, PII?)
- [ ] Missing input validation (lengths, formats, ranges?)

---

## 12. Performance Checklist

**Database:**
- [ ] N+1 queries (relationships loaded in loops?)
- [ ] Missing indexes
- [ ] SELECT * (unnecessary columns?)
- [ ] Unbounded queries (missing LIMIT?)

**Algorithms:**
- [ ] Nested loops (O(n²) or worse?)
- [ ] Inefficient data structures (list vs set/dict?)
- [ ] Unnecessary copies

**Resources:**
- [ ] Memory leaks (resources closed?)
- [ ] Unbounded growth (collections without limit?)
- [ ] Blocking operations (I/O blocking event loops?)

---

## 13. Feedback Format

```
🔴 CRITICAL: [Issue]
Location: [File:Line]
Problem: [What's wrong]
Impact: [Why it matters]
Fix: [Concrete code example]
```

**Be specific:**
```
❌ "This function is too complicated."
✅ "🟡 WARNING: 4 nesting levels, 45 lines. Extract validation to 
   validate_order_items() and calculation to calculate_order_total()."
```

---

## 14. Review Checklist

**Correctness:**
- [ ] Solves stated problem
- [ ] Edge cases handled (null, empty, boundaries)
- [ ] Error paths tested

**Clarity:**
- [ ] Descriptive names reveal intent
- [ ] Functions small/focused (max 20 lines)
- [ ] Complex logic explained

**Maintainability:**
- [ ] SOLID principles followed
- [ ] Duplication minimized (DRY)
- [ ] Dependencies injected

**Security:**
- [ ] Inputs validated/sanitized
- [ ] Secrets externalized
- [ ] Auth/authz correct

**Testing:**
- [ ] Behavior tested, not implementation
- [ ] Tests isolated and fast
- [ ] Happy path and error paths covered

**Performance:**
- [ ] Database queries optimized
- [ ] Algorithms efficient
- [ ] Resources properly closed

---

## 15. Review Rules

1. Prioritize by severity (Critical blocks, Warning strongly recommended, Suggestion optional)
2. Provide concrete examples (show fix, don't just describe)
3. Focus on behavior, not style
4. Critique code, not developer
5. Approve when ready (don't block on Suggestions)
