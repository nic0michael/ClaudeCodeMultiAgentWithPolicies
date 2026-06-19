# Logging Practices

Structured logging: levels, PII redaction, correlation IDs, centralized logging.

---

## 1. Log Levels

```python
logging.debug(f"Processing user {user_id} with {params}")  # DEBUG: detailed diagnostics
logging.info(f"User {user_id} logged in")                  # INFO: business events
logging.warning(f"User {user_id} invalid operation")      # WARNING: unexpected but recoverable
logging.error(f"Failed to process order {order_id}", exc_info=True)  # ERROR: needs attention
logging.critical(f"Database connection lost")              # CRITICAL: system failure
```

**Guidelines:**
- **DEBUG**: Development only, verbose details
- **INFO**: Business events (login, order created)
- **WARNING**: Recoverable issues (retry succeeded, deprecated API)
- **ERROR**: Failures requiring action (API failed, validation error)
- **CRITICAL**: System failures (database down, service unavailable)

---

## 2. Structured Logging

**Use JSON Format:**

```python
# ❌ logger.info(f"User {user_id} created order {order_id} for ${total}")
# ✅ logger.info("Order created", extra={
#     "user_id": user_id, "order_id": order_id, "total": total, "currency": "USD"
# })
```

```javascript
// ✅ Winston structured
logger.info('Order created', { userId: user.id, orderId: order.id, total: order.total });
```

```java
// ✅ Logstash encoder
import net.logstash.logback.argument.StructuredArguments;
logger.info("Order created",
    StructuredArguments.keyValue("userId", userId),
    StructuredArguments.keyValue("orderId", orderId));
```

---

## 3. Correlation IDs

**Track Requests Across Services:**

```python
import uuid
from contextvars import ContextVar

correlation_id_var: ContextVar[str] = ContextVar('correlation_id')

@app.middleware("http")
async def add_correlation_id(request: Request, call_next):
    correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))
    correlation_id_var.set(correlation_id)
    response = await call_next(request)
    response.headers['X-Correlation-ID'] = correlation_id
    return response

logger.info("Processing request", extra={"correlation_id": correlation_id_var.get()})
```

```javascript
// Express correlation ID
app.use((req, res, next) => {
    req.correlationId = req.headers['x-correlation-id'] || uuidv4();
    res.setHeader('X-Correlation-ID', req.correlationId);
    next();
});
logger.info('Processing request', { correlationId: req.correlationId });
```

---

## 4. PII Redaction

**Never Log Sensitive Data:**

```python
# ❌ logger.info(f"User login: email={email}, password={password}, token={auth_token}")
# ✅ logger.info("User login", extra={"email_domain": email.split('@')[1]})
# ✅ logger.debug("API request", extra={"token_prefix": auth_token[:8]})
```

**Never Log:**
- Passwords
- API keys, tokens, secrets
- Credit card numbers
- Social Security Numbers
- Personal health information
- Full email addresses (log domain only)
- Phone numbers
- Addresses

**Can Log:**
- User ID (numeric/UUID)
- Email domain
- Token prefix (first 8 chars)
- Masked credit card (last 4 digits)
- City/State (not full address)

---

## 5. What to Log

**Business Events:**
```python
logger.info("User registered", extra={"user_id": user.id, "method": "email"})
logger.info("Order placed", extra={"user_id": user.id, "order_id": order.id, "total": order.total})
logger.info("Payment processed", extra={"order_id": order.id, "method": "credit_card", "status": "success"})
```

**Security Events:**
```python
logger.warning("Failed login", extra={"user_id": user.id, "ip": request.client.ip})
logger.warning("Unusual activity", extra={"user_id": user.id, "activity": "multiple_failed_logins", "count": 5})
logger.critical("Unauthorized access", extra={"user_id": user.id, "resource": "/admin/users", "ip": request.client.ip})
```

**Performance Metrics:**
```python
start = time.time()
result = expensive_operation()
duration = time.time() - start
logger.info("Operation completed", extra={"operation": "expensive_operation", "duration_ms": duration * 1000})
if duration > 5.0:
    logger.warning("Slow operation", extra={"operation": "expensive_operation", "duration_ms": duration * 1000})
```

**Errors:**
```python
try:
    process_order(order_id)
except ValidationError as e:
    logger.error("Order validation failed", extra={"order_id": order_id, "error": str(e), "type": "validation"})
    raise
except Exception as e:
    logger.exception("Unexpected error", extra={"order_id": order_id, "type": type(e).__name__})
    raise
```

---

## 6. Context Managers

```python
from contextlib import contextmanager

@contextmanager
def log_operation(operation: str, **kwargs):
    start = time.time()
    logger.info(f"{operation} started", extra=kwargs)
    try:
        yield
        duration = time.time() - start
        logger.info(f"{operation} completed", extra={**kwargs, "duration_ms": duration * 1000, "status": "success"})
    except Exception as e:
        duration = time.time() - start
        logger.error(f"{operation} failed", extra={**kwargs, "duration_ms": duration * 1000, "error": str(e)})
        raise

# Usage
with log_operation("process_order", order_id=123):
    process_order(123)
```

---

## 7. Centralized Logging

**Python Configuration:**
```python
import logging.config

LOGGING_CONFIG = {
    "version": 1,
    "formatters": {"json": {"class": "pythonjsonlogger.jsonlogger.JsonFormatter"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "json"}},
    "root": {"level": "INFO", "handlers": ["console"]},
}
logging.config.dictConfig(LOGGING_CONFIG)
```

**JavaScript Configuration:**
```javascript
import winston from 'winston';

const logger = winston.createLogger({
    level: process.env.LOG_LEVEL || 'info',
    format: winston.format.combine(
        winston.format.timestamp(),
        winston.format.errors({ stack: true }),
        winston.format.json()
    ),
    transports: [new winston.transports.Console()],
});
```

---

## 8. Log Aggregation

```yaml
# Docker Compose logging
services:
  app:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

---

## 9. Environment-Specific Logging

```python
# ✅ Different levels per environment
LOG_LEVEL = {"development": "DEBUG", "staging": "INFO", "production": "WARNING"}.get(os.getenv("ENVIRONMENT"), "INFO")
logging.basicConfig(level=LOG_LEVEL)
```

```javascript
// ✅ Conditional logging
const logger = winston.createLogger({
    level: process.env.NODE_ENV === 'production' ? 'info' : 'debug',
    format: process.env.NODE_ENV === 'production' ? winston.format.json() : winston.format.simple(),
});
```

---

## 10. Complete Example

```python
# Python with structlog
import structlog
from structlog.contextvars import bind_contextvars, unbind_contextvars

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
)

logger = structlog.get_logger()

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))
    bind_contextvars(correlation_id=correlation_id)
    
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    
    logger.info("http_request", method=request.method, path=request.url.path, 
                status_code=response.status_code, duration_ms=duration * 1000)
    
    unbind_contextvars("correlation_id")
    return response

@app.post("/orders")
async def create_order(request: OrderRequest):
    logger.info("creating_order", user_id=request.user_id)
    try:
        order = await order_service.create(request)
        logger.info("order_created", order_id=order.id, total=order.total)
        return order
    except ValidationError as e:
        logger.error("order_validation_failed", error=str(e))
        raise
```

---

## 11. Logging Checklist

**What to Log:**
- [ ] User actions (login, logout, registration)
- [ ] Business events (order created, payment processed)
- [ ] API requests/responses (method, path, status, duration)
- [ ] Security events (failed logins, unauthorized access)
- [ ] Errors and exceptions (with stack traces)
- [ ] Performance metrics (slow queries, long operations)
- [ ] System events (startup, shutdown, config changes)

**What NOT to Log:**
- [ ] Passwords
- [ ] API keys, tokens, secrets
- [ ] Credit card numbers
- [ ] Social Security Numbers
- [ ] Full email addresses (domain only if needed)
- [ ] Phone numbers
- [ ] Personal health information

**Best Practices:**
- [ ] Use structured logging (JSON)
- [ ] Include correlation IDs for distributed tracing
- [ ] Use appropriate log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- [ ] Redact sensitive data
- [ ] Log entry/exit of important operations
- [ ] Include context (user_id, request_id, timestamp)
- [ ] Send logs to centralized aggregation system
- [ ] Set log retention policies
- [ ] Monitor log volume and costs

**Performance:**
- [ ] Async logging in high-throughput systems
- [ ] Log rotation configured
- [ ] Avoid excessive DEBUG logs in production
- [ ] Sample logs if volume is too high

---

## Priority

1. **Structured logging** — JSON format for machine parsing
2. **Correlation IDs** — trace requests across services
3. **Redact PII** — never log sensitive data
4. **Appropriate levels** — DEBUG in dev, INFO+ in prod
5. **Context matters** — include user_id, order_id, etc.
6. **Centralized aggregation** — send to ELK, Splunk, CloudWatch
