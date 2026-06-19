# Java Coding Standards

Enterprise Java standards: Clean Code principles, Spring Boot best practices. Apply to all Java code.

---

## 1. Naming Conventions

```java
// Classes: PascalCase
public class CustomerService { }
public class OrderProcessor { }

// Interfaces: PascalCase (no 'I' prefix)
public interface PaymentGateway { }     // ✅
public interface IPaymentGateway { }    // ❌

// Methods: camelCase
public void calculateTotal() { }
public User getUserById(int id) { }
public boolean isEligible() { }

// Variables: camelCase
String customerName;
int totalAmount;
List<Product> activeProducts;

// Constants: UPPER_SNAKE_CASE
public static final int MAX_SIZE = 100;
public static final long DEFAULT_TIMEOUT = 5000L;
public static final String API_BASE_URL = "https://api.example.com";

// Packages: lowercase, no underscores
package com.company.service.impl;
package com.example.domain.model;
```

**Meaningful Names:**
```java
// ❌ BAD
int d;  // elapsed time in days
User u = getU();
if (u.getP() && u.getT() > 1000) { }

// ✅ GOOD
int elapsedTimeInDays;
User user = getUserById(id);
if (isEligibleForDiscount(user)) { }
```

**Rules:**
- Names reveal intent — no abbreviations (except DTO, ID, URL)
- Boolean methods: `is`, `has`, `can`, `should`
- Avoid noise words: `Manager`, `Processor`, `Data`, `Info`

---

## Method Design

### Small and Focused
```java
// ✅ GOOD: Small, focused method
public boolean isEligibleForDiscount(Customer customer) {
    return customer.isPremium() && customer.getTotalPurchases() > 1000;
}

// ❌ BAD: Long method doing multiple things
public void processOrder(Order order) {
    // 50+ lines of validation
    // calculation
    // database calls
    // notifications...
    // REFACTOR: Extract smaller methods
}
```

**Rules:**
- **One task per method** — Single Responsibility Principle
- **Maximum 20 lines** — If longer, extract helper methods
- **Maximum 3 parameters** — If more, create a parameter object
- **No side effects in query methods** — Methods that return values should not modify state

### Method Parameters
```java
// ❌ BAD — too many parameters
public Order createOrder(String customerName, String email, 
                        String address, String city, String zipCode,
                        List<Product> products, double discount) { }

// ✅ GOOD — parameter object
public Order createOrder(CustomerInfo customer, OrderDetails details) { }
```

### Return Values Over Output Parameters
```java
// ❌ BAD — output parameter
public void calculateTax(Order order, TaxResult result) {
    result.setTaxAmount(order.getTotal() * 0.2);
}

// ✅ GOOD — return value
public double calculateTax(Order order) {
    return order.getTotal() * 0.2;
}
```

---

## Error Handling

### Use Exceptions, Not Error Codes
```java
// ❌ BAD: Error codes
public int saveUser(User user) {
    if (user == null) return -1;
    if (user.getEmail() == null) return -2;
    return 0;
}

// ✅ GOOD: Exceptions
public void saveUser(User user) throws ValidationException {
    if (user == null) {
        throw new IllegalArgumentException("User cannot be null");
    }
    if (user.getEmail() == null) {
        throw new ValidationException("Email is required");
    }
    repository.save(user);
}
```

### Exception Rules
```java
// ✅ GOOD: Specific exceptions
try {
    User user = userService.findById(id);
    processUser(user);
} catch (UserNotFoundException e) {
    log.error("User not found: {}", id, e);
    throw new ResourceNotFoundException("User", id);
} catch (ValidationException e) {
    log.warn("Validation failed: {}", e.getMessage());
    throw e;
}

// ❌ BAD: Generic exception catching
try {
    // ...
} catch (Exception e) {
    // swallows all exceptions
}
```

**Rules:**
- Never swallow exceptions — always log or re-throw
- Use specific exceptions — avoid catching generic `Exception`
- Custom exceptions extend from appropriate base (`RuntimeException` for unchecked)
- Exception names end with "Exception": `UserNotFoundException`
- Never use exceptions for control flow

### Chameleon Mock Exception Rule
**Special Case:** Mock classes following the Chameleon Testing pattern are permitted to declare `throws Exception` on implemented methods. This exemption applies **only** to Chameleon Mock classes in `src/test/java/.../mocking/`.

```java
// ✅ ALLOWED in Chameleon Mock classes only
@Override
public User findById(Long id) throws Exception {
    switch (behaviour) {
        case PASSING_TEST:
            return new User(1L, "test@example.com");
        case THROWS_EXCEPTIONS:
            throw new Exception("Simulated exception");
    }
}
```

---

## Comments Policy

### Comments Are Code Smell
```java
// ❌ BAD: Comment explaining bad code
// Check if user is premium and has spent more than 1000
if (u.getP() && u.getT() > 1000) { }

// ✅ GOOD: Self-documenting code
if (isEligibleForDiscount(user)) { }
```

### Only Javadoc Allowed
```java
// ✅ GOOD: Javadoc on public API
/**
 * Calculates the final price after applying discounts.
 * 
 * @param basePrice The original price before discounts
 * @param customer  The customer receiving the discount
 * @return The final price after discount
 * @throws ValidationException if basePrice is negative
 */
public double calculateFinalPrice(double basePrice, Customer customer) 
        throws ValidationException {
    if (basePrice < 0) {
        throw new ValidationException("Price cannot be negative");
    }
    return basePrice * (1 - calculateDiscountRate(customer));
}
```

**Rules:**
- **Only Javadoc on public classes and public methods**
- **No Javadoc on private methods** — they should be self-documenting
- **No inline comments** — refactor the code instead
- **No commented-out code** — use version control

---

## Class Design

### Single Responsibility
```java
// ❌ BAD: God class doing everything
public class OrderManager {
    public void createOrder() { }
    public void validateOrder() { }
    public void saveOrder() { }
    public void sendEmail() { }
    public void processPayment() { }
}

// ✅ GOOD: Separate responsibilities
public class OrderService {
    private final OrderValidator validator;
    private final OrderRepository repository;
    private final NotificationService notificationService;
    private final PaymentService paymentService;
}
```

### Prefer Composition Over Inheritance
```java
// ❌ BAD: Deep inheritance
public class Animal { }
public class Mammal extends Animal { }
public class Dog extends Mammal { }

// ✅ GOOD: Composition
public class Dog {
    private final MovementBehavior movement;
    private final SoundBehavior sound;
}
```

---

## SOLID Principles

### Single Responsibility Principle (SRP)
```java
// ✅ GOOD: One reason to change
public class UserService {
    public User createUser(UserRequest request) { }
    public User findById(Long id) { }
}

public class EmailService {
    public void sendWelcomeEmail(User user) { }
}
```

### Open/Closed Principle (OCP)
```java
// ✅ GOOD: Open for extension, closed for modification
public interface PaymentStrategy {
    void processPayment(Order order);
}

public class CreditCardPayment implements PaymentStrategy { }
public class PayPalPayment implements PaymentStrategy { }
```

### Liskov Substitution Principle (LSP)
```java
// ✅ GOOD: Subtypes can replace base types
public interface Vehicle {
    void start();
}

public class Car implements Vehicle {
    @Override
    public void start() { /* electric start */ }
}
```

### Interface Segregation Principle (ISP)
```java
// ❌ BAD: Fat interface
public interface Worker {
    void work();
    void eat();
    void sleep();
}

// ✅ GOOD: Segregated interfaces
public interface Workable {
    void work();
}

public interface Eatable {
    void eat();
}
```

### Dependency Inversion Principle (DIP)
```java
// ✅ GOOD: Depend on abstractions
public class OrderService {
    private final PaymentGateway paymentGateway;  // Interface, not implementation
    
    public OrderService(PaymentGateway paymentGateway) {
        this.paymentGateway = paymentGateway;
    }
}
```

---

## Collections and Streams

### Use Streams for Data Processing
```java
// ✅ GOOD
List<String> activeUserNames = users.stream()
    .filter(User::isActive)
    .map(User::getName)
    .collect(Collectors.toList());

double averagePrice = products.stream()
    .mapToDouble(Product::getPrice)
    .average()
    .orElse(0.0);
```

### Initialize Collections
```java
// ✅ GOOD: Initialize collection fields
@Entity
public class Order {
    @OneToMany
    private List<OrderItem> items = new ArrayList<>();
    
    // Never return null for collections
    public List<OrderItem> getItems() {
        return items;  // Always returns a list, never null
    }
}

// ❌ BAD: Null collection
private List<OrderItem> items;  // Can cause NullPointerException
```

---

## Null Safety

### Use Optional for Return Values
```java
// ✅ GOOD
public Optional<User> findByEmail(String email) {
    return repository.findByEmail(email);
}

// Usage
userService.findByEmail(email)
    .ifPresent(user -> sendEmail(user));
```

### Never Return Null for Collections
```java
// ✅ GOOD
public List<Product> findProducts() {
    List<Product> products = repository.findAll();
    return products != null ? products : Collections.emptyList();
}

// ❌ BAD
public List<Product> findProducts() {
    return repository.findAll();  // Could return null
}
```

---

## Best Practices Summary

1. **Meaningful names** — Reveal intent, no abbreviations
2. **Small methods** — One task, max 20 lines, max 3 parameters
3. **Use exceptions** — Not error codes
4. **Only Javadoc** — No inline comments, no commented code
5. **SOLID principles** — SRP, OCP, LSP, ISP, DIP
6. **Composition over inheritance**
7. **Streams for collections** — Functional style
8. **Optional for nullable** — Never return null
9. **Initialize collections** — Never null, use `new ArrayList<>()`
10. **Specific exceptions** — Custom exceptions, never swallow
