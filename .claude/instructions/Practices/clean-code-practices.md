# Clean Code Practices

## 1. Core Principles

**KISS (Keep It Simple Stupid):**
- Solve current problem, not hypothetical future ones (YAGNI)
- Choose straightforward over clever
- Prioritize reliability over sophistication

**Boring Code is Good Code:**
- Predictable, easy-to-understand
- No clever tricks or code golf
- Minimize cognitive load

**Law of Demeter:**
- Object talks to immediate friends only
- Don't chain: `customer.getAddress().getCity().getZipCode()`
- Delegate: `customer.getZipCode()`

---

## 2. Naming

**Reveal Intent:**
```java
// ❌ int d;
// ✅ int elapsedTimeInDays;
```

**No Abbreviations:**
```java
// ❌ String usrNm; int cnt;
// ✅ String userName; int count;
```
Exception: ID, URL, DTO, API

**Use Domain Language:**
```java
// ✅ Invoice, billTo, lineItems, paymentTerms
// ❌ Document, entity1, items, config
```

---

## 3. Functions

**Small and Focused:**
- One task per function (SRP)
- Max 20 lines
- Max 3 parameters (use parameter object if more)

**No Side Effects:**
```java
// ❌ getUser() modifies lastAccessed
// ✅ getUser() only queries, recordAccess() modifies
```

**Do One Thing:**
```java
// ✅ isEligibleForDiscount(), calculateDiscount(), applyDiscount()
// ❌ processOrderAndValidateAndSaveAndNotify()
```

---

## 4. Comments

**Comments Are Code Smell:**
- Good code is self-documenting
- If comment needed, refactor code

**Acceptable:**
- Javadoc on public APIs
- Legal comments (copyright)
- TODO (temporary)

**Forbidden:**
```java
// ❌ Explaining what code does
// ❌ Commented-out code
// ❌ Noise comments (// Default constructor)
// ❌ Journal comments (// 2024-01-15: Changed...)
```

---

## 5. Error Handling

**Exceptions Over Error Codes:**
```java
// ❌ return -1; return -2;
// ✅ throw new ValidationException("Email required");
```

**Never Swallow Exceptions:**
```java
// ❌ catch (Exception e) { }
// ✅ catch (PaymentException e) { log.error(...); throw new OrderProcessingException(...); }
```

**Use Specific Exceptions:**
```java
// ❌ catch (Exception e)
// ✅ catch (UserNotFoundException e), catch (DatabaseException e)
```

---

## 6. Don't Repeat Yourself (DRY)

```java
// ❌ Duplicated formula in multiple methods
// ✅ Extract common logic: calculateBasePrice()
```

---

## 7. Code Organization

**Vertical Ordering:**
- High-level concepts at top
- Details at bottom
- Related functions close together

**Single Level of Abstraction:**
```java
// ✅ processOrder() { validateOrder(); calculateTotals(); saveOrder(); }
// ❌ processOrder() mixing high-level calls with low-level loops
```

---

## 8. Best Practices Checklist

- [ ] KISS — Simple, avoid over-engineering
- [ ] Boring code — Predictable over clever
- [ ] Names reveal intent (WHY, WHAT, HOW)
- [ ] Small functions (one thing, max 20 lines, max 3 params)
- [ ] No comments except Javadoc on public APIs
- [ ] Exceptions, not error codes
- [ ] DRY — No duplication
- [ ] Single Responsibility Principle
- [ ] Law of Demeter — No method chaining
- [ ] Vertical ordering — High-level at top
