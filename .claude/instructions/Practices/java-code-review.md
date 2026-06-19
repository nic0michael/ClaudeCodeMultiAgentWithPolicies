# Java Code Review Standards

**Prerequisites:** Read [code-review-practices.md](./code-review-practices.md) for universal principles.

---

## 1. Naming Conventions

```java
public class UserService { }          // PascalCase for classes
public interface OrderRepository { }  // PascalCase for interfaces
public enum OrderStatus { }           // PascalCase for enums
public void calculateTotal() { }      // camelCase for methods
private int orderCount;               // camelCase for variables
public static final int MAX_RETRIES = 3;  // UPPER_SNAKE_CASE for constants
package com.company.order.service;    // lowercase for packages
```

---

## 2. Method Design

**Max 20 Lines:**
```java
// ✅ Extract focused methods
public Order processOrder(OrderRequest request) {
    validateOrder(request);
    Order order = createOrder(request);
    saveOrder(order);
    sendConfirmation(request.getEmail());
    return order;
}
```

**Max 3 Parameters:**
```java
// ❌ public User createUser(String name, String email, int age, String address, String phone, String country, String zipCode)
// ✅ public User createUser(UserCreationRequest request)
```

---

## 3. Exception Handling

**Never Swallow:**
```java
// 🔴 CRITICAL: try { criticalOperation(); } catch (Exception e) { }
// ✅ try { criticalOperation(); } catch (Exception e) { log.error(...); throw new ProcessingException(..., e); }
```

**Catch Specific:**
```java
// ❌ catch (Exception e)
// ✅ catch (NotFoundException e) { ... } catch (ProcessingException e) { ... }
```

**Custom Hierarchy:**
```java
public class ApplicationException extends RuntimeException {
    public ApplicationException(String message, Throwable cause) { super(message, cause); }
}
public class ValidationException extends ApplicationException { }
public class NotFoundException extends ApplicationException { }
```

---

## 4. Null Safety

**Return Optional:**
```java
// ❌ public User findUser(Long id) { return repository.findById(id); }  // May be null
// ✅ public Optional<User> findUser(Long id) { return repository.findById(id); }
// Usage: findUser(123L).ifPresent(this::process);
// Or: User user = findUser(123L).orElseThrow(() -> new NotFoundException(...));
```

**Never Pass Null:**
```java
// ✅ public void processOrder(@NonNull Order order)
// ✅ Validate at boundaries with @Valid
```

---

## 5. Collections and Streams

**Use Streams:**
```java
// ✅ List<String> names = users.stream()
//     .filter(User::isActive)
//     .map(User::getName)
//     .collect(Collectors.toList());
```

**Initialize Collections:**
```java
// ❌ private List<String> tags;  // null
// ✅ private List<String> tags = new ArrayList<>();
// ✅ private List<String> tags = List.of();  // Immutable empty
```

**Don't Return Null Collections:**
```java
// ❌ return null;
// ✅ return Collections.emptyList();
```

---

## 6. Spring Boot

**Controller:**
```java
@RestController
@RequestMapping("/api/v1/users")
@RequiredArgsConstructor
public class UserController {
    private final UserService userService;
    
    @GetMapping("/{id}")
    public ResponseEntity<UserResponse> getUser(@PathVariable Long id) {
        User user = userService.findById(id)
            .orElseThrow(() -> new NotFoundException("User not found"));
        return ResponseEntity.ok(toResponse(user));
    }
    
    @PostMapping
    public ResponseEntity<UserResponse> createUser(@Valid @RequestBody UserCreateRequest request) {
        User user = userService.create(request);
        return ResponseEntity.status(HttpStatus.CREATED).body(toResponse(user));
    }
}
```

**Controller Checklist:**
- [ ] Returns `ResponseEntity<T>`, not plain objects
- [ ] Uses `@Valid` for request validation
- [ ] Correct HTTP status codes (200, 201, 204, 404)
- [ ] No business logic in controller
- [ ] Uses DTOs, not domain entities in responses

**Service:**
```java
@Service
@RequiredArgsConstructor
@Slf4j
public class UserService {
    private final UserRepository userRepository;
    
    @Transactional
    public User create(UserCreateRequest request) {
        User user = User.builder()
            .name(request.getName())
            .email(request.getEmail())
            .status(UserStatus.ACTIVE)
            .build();
        User saved = userRepository.save(user);
        log.info("Created user with id {}", saved.getId());
        return saved;
    }
    
    @Transactional(readOnly = true)
    public Optional<User> findById(Long id) {
        return userRepository.findById(id);
    }
}
```

**Service Checklist:**
- [ ] Uses `@Transactional` appropriately
- [ ] Uses `@Transactional(readOnly = true)` for queries
- [ ] Contains business logic, not controller concerns
- [ ] Dependencies injected via constructor
- [ ] Logs important operations

**Repository:**
```java
@Repository
public interface UserRepository extends JpaRepository<User, Long> {
    Optional<User> findByEmail(String email);
    
    @Query("SELECT u FROM User u WHERE u.status = :status")
    List<User> findByStatus(@Param("status") UserStatus status);
}
```

**Repository Checklist:**
- [ ] Extends `JpaRepository<Entity, ID>`
- [ ] Uses JPQL, not native SQL (unless necessary)
- [ ] Returns `Optional<T>` for single results
- [ ] No business logic in repository

---

## 7. JPA Entity Design

```java
@Entity
@Table(name = "users")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class User {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false, length = 100)
    private String name;
    
    @Column(nullable = false, unique = true, length = 255)
    private String email;
    
    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private UserStatus status;
    
    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Order> orders = new ArrayList<>();
    
    @CreatedDate
    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;
    
    @LastModifiedDate
    @Column(nullable = false)
    private LocalDateTime updatedAt;
}
```

**Entity Checklist:**
- [ ] Uses `GenerationType.IDENTITY` for primary keys
- [ ] Uses `EnumType.STRING` (not ORDINAL) for enums
- [ ] Initializes collections to avoid null
- [ ] Uses `@Column(nullable = false)` where appropriate
- [ ] Uses `@CreatedDate` and `@LastModifiedDate` for audit fields
- [ ] Lazy loading for relationships (default for `@OneToMany`, `@ManyToMany`)

**Avoid N+1 Queries:**
```java
// 🔴 CRITICAL: List<User> users = userRepository.findAll();
//              for (User user : users) { user.getOrders().size(); }  // N queries!

// ✅ @Query("SELECT u FROM User u LEFT JOIN FETCH u.orders WHERE u.id = :id")
//    Optional<User> findByIdWithOrders(@Param("id") Long id);

// ✅ @EntityGraph(attributePaths = {"orders"})
//    List<User> findAll();
```

---

## 8. Testing with JUnit 5

**Test Naming:**
```java
@Test
void createUser_withValidData_returnsUser() {
    // Arrange
    UserCreateRequest request = new UserCreateRequest("Alice", "alice@example.com");
    
    // Act
    User user = userService.create(request);
    
    // Assert
    assertThat(user.getName()).isEqualTo("Alice");
}

@Test
void createUser_withInvalidEmail_throwsValidationException() {
    assertThrows(ValidationException.class, () -> userService.create(request));
}
```

**Test Behavior, Not Mocks:**
```java
// 🟡 WARNING: verify(orderRepository).save(order);  // Testing mock
// ✅ Use in-memory repository or @DataJpaTest, test actual behavior
```

---

## 9. Lombok Usage

**Approved:**
```java
@Getter, @Setter, @NoArgsConstructor, @AllArgsConstructor, @Builder, @Slf4j, @RequiredArgsConstructor
```

**Avoid:**
```java
// 🟡 WARNING: @Data on entities (generates equals/hashCode based on all fields)
// ✅ Use @Getter @Setter @EqualsAndHashCode(onlyExplicitlyIncluded = true)
//    @EqualsAndHashCode.Include on @Id field
```

---

## 10. Security Review

**SQL Injection:**
```java
// 🔴 CRITICAL: entityManager.createNativeQuery("SELECT * FROM users WHERE email = '" + email + "'")
// ✅ String query = "SELECT * FROM users WHERE email = :email";
//    entityManager.createNativeQuery(query, User.class).setParameter("email", email);
```

**Mass Assignment:**
```java
// 🔴 CRITICAL: public User createUser(@RequestBody User user)  // User can set isAdmin!
// ✅ public User createUser(@Valid @RequestBody UserCreateRequest request)
//    User user = User.builder().name(request.getName()).role(UserRole.USER).build();
```

**Hardcoded Secrets:**
```java
// 🔴 CRITICAL: String apiKey = "sk_live_abc123xyz";
// ✅ @Value("${api.key}") private String apiKey;
```

---

## 11. Performance Review

**N+1 Queries:**
```java
// 🔴 CRITICAL: List<User> users = userRepository.findAll();  // 1 query
//              for (User user : users) { user.getOrders().size(); }  // N queries
// ✅ @Query("SELECT u FROM User u LEFT JOIN FETCH u.orders")
```

**String Concatenation:**
```java
// 🟡 WARNING: String result = ""; for (String item : items) { result += item + ","; }
// ✅ StringBuilder result = new StringBuilder(); for (String item : items) { result.append(item).append(","); }
// ✅ String result = items.stream().collect(Collectors.joining(","));
```

---

## 12. Review Checklist

**Java Conventions:**
- [ ] PascalCase for classes, interfaces, enums
- [ ] camelCase for methods and variables
- [ ] UPPER_SNAKE_CASE for constants
- [ ] Package names lowercase

**Methods:**
- [ ] Max 20 lines per method
- [ ] Max 3 parameters (use objects for more)
- [ ] No side effects in getters

**Exception Handling:**
- [ ] Never swallow exceptions
- [ ] Catch specific exceptions, not `Exception`
- [ ] Custom exception hierarchy

**Null Safety:**
- [ ] Return `Optional<T>` instead of null
- [ ] Initialize collections on declaration
- [ ] Don't return null collections

**Spring Boot:**
- [ ] Controllers return `ResponseEntity<T>`
- [ ] Services use `@Transactional`
- [ ] Repositories extend `JpaRepository`
- [ ] DTOs for API requests/responses

**JPA Entities:**
- [ ] `GenerationType.IDENTITY` for IDs
- [ ] `EnumType.STRING` for enums
- [ ] No N+1 queries
- [ ] Collections initialized to avoid null

**Testing:**
- [ ] Test names: `method_condition_expected`
- [ ] AAA pattern (Arrange, Act, Assert)
- [ ] Test behavior, not implementation
- [ ] Integration tests use real DB (Testcontainers)

**Security:**
- [ ] No SQL injection (use parameterized queries)
- [ ] No mass assignment (use DTOs)
- [ ] No hardcoded secrets
- [ ] Input validation with `@Valid`

---

## Priority

1. Read [code-review-practices.md](./code-review-practices.md) for universal principles
2. Prioritize: 🔴 CRITICAL > 🟡 WARNING > 🔵 SUGGESTION
3. Provide concrete Java examples
4. Be constructive — focus on improving code quality
