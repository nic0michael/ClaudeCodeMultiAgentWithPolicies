# Error Handling Practices

## 1. Core Principles

**Never Swallow Exceptions:**
```java
// ❌ catch (Exception e) { }
// ✅ logger.error("...", e); throw new ServiceException("...", e);
```

**Catch Specific Exceptions:**
```python
// ❌ except Exception:
// ✅ except UserNotFoundError: / except DatabaseError:
```

**Fail Fast:**
- Validate input at function entry
- Don't waste work before validation

---

## 2. Exception Hierarchies

**Java:**
```java
public class ServiceException extends RuntimeException {
    public ServiceException(String message, Throwable cause) {
        super(message, cause);
    }
}

public class UserNotFoundException extends ServiceException { }
public class ValidationException extends ServiceException { }
```

**Python:**
```python
class ServiceError(Exception): pass
class UserNotFoundError(ServiceError): pass
class ValidationError(ServiceError): pass
class DatabaseError(ServiceError): pass
```

**TypeScript:**
```typescript
export class ServiceError extends Error { }
export class UserNotFoundError extends ServiceError { }
export class ValidationError extends ServiceError { }
```

---

## 3. Use Exceptions, Not Error Codes

```java
// ❌ return -1; return -2;
// ✅ throw new ValidationException("Email is required");
```

---

## 4. Retry Strategies

**Exponential Backoff:**
```python
def retry_with_backoff(func, max_retries=3, initial_delay=1.0, backoff_factor=2.0):
    delay = initial_delay
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            logger.warning(f"Attempt {attempt + 1} failed. Retrying in {delay}s...")
            time.sleep(delay)
            delay *= backoff_factor
```

**Circuit Breaker Pattern:**
- States: CLOSED → OPEN → HALF_OPEN
- Threshold: N failures → open circuit
- Timeout: After T seconds → half-open (test request)
- Success → close circuit

---

## 5. Graceful Degradation

**Fallback Values:**
```java
try {
    return recommendationService.get(userId);
} catch (ServiceException e) {
    logger.warn("Service failed, returning fallback", e);
    return getFallbackData();
}
```

**Cache Previous Result:**
```java
try {
    WeatherData data = weatherApi.fetch(city);
    cache.put(city, data);
    return data;
} catch (ApiException e) {
    return cache.get(city);  // Return stale data
}
```

---

## 6. Error Context

**Include Relevant Details:**
```python
# ❌ raise ValueError("Invalid amount")
# ✅ raise ValueError(f"Transfer amount must be positive: {amount}")
# ✅ raise InsufficientFundsError(
#       f"Account {from_account} has insufficient funds. "
#       f"Balance: {balance}, Required: {amount}"
#     )
```

**Preserve Stack Trace:**
```java
// ✅ throw new ServiceException("Failed to save user", e);
// ❌ throw new ServiceException("Failed to save user");
```

---

## 7. HTTP API Error Responses

**Structured Format:**
```typescript
interface ErrorResponse {
  error: string;
  message: string;
  details?: Record<string, string>;
  timestamp: string;
  path: string;
}
```

**Status Codes:**
- 400: ValidationError
- 401: UnauthorizedError
- 404: NotFoundError
- 500: InternalServerError (generic message, don't expose internals)

**Centralized Error Handler:**
```typescript
app.use((err, req, res, next) => {
  if (err instanceof ValidationError) return res.status(400).json({...});
  if (err instanceof UserNotFoundError) return res.status(404).json({...});
  logger.error("Unhandled error", { error: err });
  res.status(500).json({ error: "InternalServerError", ... });
});
```

---

## 8. Logging Errors

**Log Levels:**
- WARNING: Expected errors (UserNotFoundError)
- ERROR: Unexpected errors (unhandled exceptions)

**Include Context:**
```java
// ✅ logger.error("Failed to process order: orderId={}, userId={}", orderId, userId, e);
// ❌ logger.error("Error", e);
```

---

## 9. Error Recovery

**Transactional Rollback:**
```java
@Transactional
public Order createOrder(OrderRequest request) {
    // If any exception, entire transaction rolls back
}
```

**Compensating Actions:**
```python
def create_user_with_profile(user_data, profile_data):
    user = None
    try:
        user = create_user(user_data)
        create_profile(user.id, profile_data)
        return user
    except Exception as e:
        if user:
            delete_user(user.id)  # Compensate
        raise
```

---

## 10. Error Prevention

**Input Validation:**
- Validate early at function entry
- Use schema validation libraries (Zod, Joi, Pydantic)

**Defensive Programming:**
- Null checks before dereferencing
- Use Optional/Maybe types
- Validate method arguments

---

## 11. Don't Use Exceptions for Control Flow

```java
// ❌ try { return find(email); } catch (NotFound e) { return create(email); }
// ✅ return findByEmail(email).orElseGet(() -> create(email));
```

---

## 12. Error Handling Checklist

**Code Review:**
- [ ] No empty catch blocks
- [ ] Catch specific exceptions, not generic Exception
- [ ] Log errors with context (correlation ID, user ID)
- [ ] Don't expose sensitive data in error messages
- [ ] Don't expose stack traces to end users
- [ ] Custom exceptions extend base exception class
- [ ] Error messages clear and actionable
- [ ] Transactions roll back on failure
- [ ] Retry transient errors (network, database)
- [ ] Circuit breakers for external services

**API Endpoints:**
- [ ] Return appropriate HTTP status codes
- [ ] Consistent error response format
- [ ] Validation errors include field details
- [ ] 500 errors logged server-side
- [ ] Generic message for 500 (don't expose internals)
- [ ] Correlation ID in response headers

---

## Summary

1. Never swallow exceptions (log or rethrow)
2. Catch specific exceptions
3. Fail fast (validate early)
4. Custom exception hierarchy
5. Retry transient failures (exponential backoff)
6. Circuit breakers for external services
7. Include context in errors
8. Preserve stack traces
9. Structured error responses (consistent format)
10. Log at appropriate level (WARNING/ERROR)
