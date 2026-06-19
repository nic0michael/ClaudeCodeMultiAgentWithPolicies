# Java Spring Boot Standards

Enterprise Spring Boot standards: project structure, JPA, repositories, services, controllers, DTOs, security, configuration.

---

## 1. Project Structure

```
src/main/java/{base.package}/
├── controller/           # @RestController
├── service/              # @Service business logic
│   └── impl/
├── repository/           # JpaRepository interfaces
├── model/                # @Entity JPA
├── dto/                  # Request/Response DTOs
│   ├── request/
│   └── response/
├── config/               # @Configuration
│   ├── SecurityConfig.java
│   ├── OpenApiConfig.java
│   └── DataInitializer.java
├── exception/            # Custom exceptions
│   └── GlobalExceptionHandler.java
└── security/
    ├── JwtTokenProvider.java
    ├── JwtTokenFilter.java
    └── UserDetailsServiceImpl.java

src/main/resources/
├── application.yml
├── application-prod.yml
└── db/migration/
    ├── V1__init_schema.sql
    └── V2__seed_data.sql
```

---

## 2. JPA Entity Standards

```java
@Entity
@Table(name = "products")
public class Product {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 200)
    private String name;

    @Column(nullable = false)
    private String category;

    @Column(nullable = false)
    private BigDecimal price;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private ProductStatus status;

    @CreatedDate
    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @LastModifiedDate
    @Column(nullable = false)
    private LocalDateTime updatedAt;

    // Getters and setters
}
```

**Rules:**
1. **Primary Key:** `@Id` + `@GeneratedValue(strategy = GenerationType.IDENTITY)`, use `Long` (not primitive `long`)
2. **Column Constraints:** Use `@Column(nullable = false)` for required, `unique = true` for uniqueness, `length` for String
3. **Enums:** Always `@Enumerated(EnumType.STRING)` — never `ORDINAL`
4. **Timestamps:** Use `@CreatedDate` and `@LastModifiedDate`, enable auditing:
   ```java
   @Configuration
   @EnableJpaAuditing
   public class JpaConfig { }
   ```
5. **Entity Design:** Data only, no business logic, never expose directly (use DTOs)

**Relationships:**

```java
// One-to-Many (Owned Collection)
@Entity
public class Order {
    @OneToMany(cascade = CascadeType.ALL, orphanRemoval = true)
    @JoinColumn(name = "order_id")
    private List<OrderItem> items = new ArrayList<>();
    
    public void addItem(OrderItem item) { items.add(item); }
    public void removeItem(OrderItem item) { items.remove(item); }
}

// Many-to-One (Reference)
@Entity
public class Product {
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "category_id", nullable = false)
    private Category category;
}

// Many-to-Many
@Entity
public class User {
    @ManyToMany(fetch = FetchType.LAZY)
    @JoinTable(
        name = "user_roles",
        joinColumns = @JoinColumn(name = "user_id"),
        inverseJoinColumns = @JoinColumn(name = "role_id")
    )
    private Set<Role> roles = new HashSet<>();
}
```

**Relationship Rules:**
1. **Cascading:** Use `CascadeType.ALL` + `orphanRemoval = true` on owned child collections; never cascade on `@ManyToOne`
2. **Fetch Type:** Use `FetchType.LAZY` on `@ManyToOne` and `@ManyToMany` — avoid N+1 queries; never use `EAGER`
3. **Collections:** Initialize inline: `= new ArrayList<>()`; never leave null; use `List` for ordered, `Set` for unique
4. **Join Columns:** Always use `@JoinColumn` to name FK explicitly (convention: `{entity}_id`)

---

## 3. Repository Standards

```java
@Repository
public interface ProductRepository extends JpaRepository<Product, Long> {
    List<Product> findByCategory(String category);
    Optional<Product> findByNameIgnoreCase(String name);

    @Query("SELECT p FROM Product p WHERE p.price BETWEEN :min AND :max")
    List<Product> findByPriceRange(@Param("min") BigDecimal min, @Param("max") BigDecimal max);
}
```

**Rules:**
1. **Extend JpaRepository<Entity, Long>** — Spring Data generates implementations
2. **Method Naming:** Use Spring Data conventions: `findBy`, `existsBy`, `countBy`, `deleteBy`
3. **Return Types:** `Optional<T>` for single-result (might not exist), `List<T>` for multi-result; never return `null`
4. **Custom Queries:** Use `@Query` for complex queries, named parameters `@Param("name")`, prefer JPQL over native SQL
5. **No Business Logic** — data access only

---

## 4. Service Layer Standards

```java
@Service
@Transactional(readOnly = true)
public class ProductService {
    private final ProductRepository repository;

    public ProductService(ProductRepository repository) {
        this.repository = repository;
    }

    public ProductResponse findById(Long id) {
        Product product = repository.findById(id)
            .orElseThrow(() -> new ResourceNotFoundException("Product", id));
        return ProductMapper.toResponse(product);
    }

    public List<ProductResponse> findAll() {
        return repository.findAll().stream()
            .map(ProductMapper::toResponse)
            .collect(Collectors.toList());
    }

    @Transactional
    public ProductResponse create(ProductRequest request) {
        Product product = ProductMapper.toEntity(request);
        Product saved = repository.save(product);
        return ProductMapper.toResponse(saved);
    }

    @Transactional
    public ProductResponse update(Long id, ProductRequest request) {
        Product product = repository.findById(id)
            .orElseThrow(() -> new ResourceNotFoundException("Product", id));
        ProductMapper.updateEntity(product, request);
        Product updated = repository.save(product);
        return ProductMapper.toResponse(updated);
    }

    @Transactional
    public void delete(Long id) {
        if (!repository.existsById(id)) throw new ResourceNotFoundException("Product", id);
        repository.deleteById(id);
    }
}
```

**Rules:**
1. **Annotations:** `@Service` on class, `@Transactional(readOnly = true)` on class, `@Transactional` on write methods
2. **Constructor Injection:** Use constructor (not `@Autowired` field), mark fields `final`, use Lombok `@RequiredArgsConstructor`
3. **Return DTOs, Not Entities:** Services return DTOs; use mappers for Entity ↔ DTO conversion
4. **Exception Handling:** Throw custom exceptions, use `orElseThrow()` for Optional; never return `null`

---

## 5. Controller Standards

```java
@RestController
@RequestMapping("/api/v1/products")
public class ProductController {
    private final ProductService service;

    public ProductController(ProductService service) {
        this.service = service;
    }

    @GetMapping
    public ResponseEntity<List<ProductResponse>> findAll() {
        return ResponseEntity.ok(service.findAll());
    }

    @GetMapping("/{id}")
    public ResponseEntity<ProductResponse> findById(@PathVariable Long id) {
        return ResponseEntity.ok(service.findById(id));
    }

    @PostMapping
    public ResponseEntity<ProductResponse> create(@RequestBody @Valid ProductRequest request) {
        ProductResponse created = service.create(request);
        return ResponseEntity.status(HttpStatus.CREATED).body(created);
    }

    @PutMapping("/{id}")
    public ResponseEntity<ProductResponse> update(@PathVariable Long id, @RequestBody @Valid ProductRequest request) {
        return ResponseEntity.ok(service.update(id, request));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        service.delete(id);
        return ResponseEntity.noContent().build();
    }
}
```

**Rules:**
1. **Annotations:** `@RestController`, `@RequestMapping` for base path
2. **HTTP Mappings:** `@GetMapping`, `@PostMapping`, `@PutMapping`, `@PatchMapping`, `@DeleteMapping`
3. **Validation:** Use `@Valid` on request bodies; define rules in DTOs
4. **Response Entities:** `200 OK` → `ResponseEntity.ok()`, `201 Created` → `ResponseEntity.status(HttpStatus.CREATED)`, `204 No Content` → `ResponseEntity.noContent().build()`
5. **Parameters:** `@PathVariable` for IDs, `@RequestParam` for query params, `@RequestBody` for payload

---

## 6. DTO Standards

```java
// Request DTO (Inbound)
public class ProductRequest {
    @NotBlank(message = "Name is required")
    @Size(max = 200, message = "Name must not exceed 200 characters")
    private String name;

    @NotBlank(message = "Category is required")
    private String category;

    @NotNull(message = "Price is required")
    @DecimalMin(value = "0.0", message = "Price must be positive")
    private BigDecimal price;

    // Getters and setters
}

// Response DTO (Outbound)
public class ProductResponse {
    private Long id;
    private String name;
    private String category;
    private BigDecimal price;
    private String status;
    private LocalDateTime createdAt;

    // Getters and setters
}
```

**Rules:**
1. **Separate Request and Response:** Request DTOs have validation; Response DTOs have all fields (no sensitive data)
2. **Validation Annotations:** `@NotNull`, `@NotBlank`, `@NotEmpty`, `@Size`, `@Min`, `@Max`, `@Email`, `@Pattern`, `@Past`, `@Future`
3. **No Business Logic:** Data containers only, getters/setters only
4. **Mapping:** Use mappers for Entity ↔ DTO; never expose entity structure

---

## 7. Exception Handling

```java
// Custom Exceptions
public class ResourceNotFoundException extends RuntimeException {
    public ResourceNotFoundException(String resource, Long id) {
        super(String.format("%s not found with id: %d", resource, id));
    }
}

public class ValidationException extends RuntimeException {
    public ValidationException(String message) { super(message); }
}

// Global Handler
@RestControllerAdvice
public class GlobalExceptionHandler {
    @ExceptionHandler(ResourceNotFoundException.class)
    public ResponseEntity<ErrorResponse> handleResourceNotFound(
            ResourceNotFoundException ex, WebRequest request) {
        ErrorResponse error = new ErrorResponse(
            HttpStatus.NOT_FOUND.value(),
            ex.getMessage(),
            request.getDescription(false)
        );
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(error);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidationException(
            MethodArgumentNotValidException ex, WebRequest request) {
        // Build validation error response
        return ResponseEntity.status(HttpStatus.UNPROCESSABLE_ENTITY).body(error);
    }
}
```

---

## 8. Security Configuration

```java
@Configuration
@EnableWebSecurity
@EnableMethodSecurity
public class SecurityConfig {
    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        http
            .csrf(csrf -> csrf.disable())
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/v1/auth/**").permitAll()
                .requestMatchers("/api/v1/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated()
            )
            .sessionManagement(session -> session
                .sessionCreationPolicy(SessionCreationPolicy.STATELESS)
            )
            .addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class);
        
        return http.build();
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}
```

---

## 9. Configuration Standards

```yaml
# application.yml
spring:
  application:
    name: my-app
  
  datasource:
    url: jdbc:postgresql://localhost:5432/mydb
    username: ${DB_USER:dev}
    password: ${DB_PASSWORD:dev}
  
  jpa:
    hibernate:
      ddl-auto: validate
    show-sql: false
    properties:
      hibernate:
        format_sql: true
  
  flyway:
    enabled: true
    baseline-on-migrate: true

server:
  port: 8080
```

**Rules:**
1. **Environment Variables:** Use `${VAR:default}` syntax; never commit secrets
2. **JPA Settings:** `ddl-auto: validate` in production, `update` in dev (caution), never `create` or `create-drop` in production
3. **Flyway:** Enable for migrations, use sequential versioning

---

## 10. Best Practices Summary

1. **Entities** — Data only, no business logic, never expose directly
2. **DTOs** — Separate request/response, validation on request
3. **Repositories** — Extend JpaRepository, no implementations
4. **Services** — Business logic, @Transactional, return DTOs
5. **Controllers** — Thin layer, delegate to services, return ResponseEntity
6. **Validation** — @Valid on request bodies, validation annotations in DTOs
7. **Exception Handling** — Custom exceptions, @RestControllerAdvice
8. **Security** — JWT, BCrypt passwords, role-based access
9. **Configuration** — Environment variables for secrets, profiles for environments
10. **Migrations** — Flyway, sequential versioning, never modify applied migrations
