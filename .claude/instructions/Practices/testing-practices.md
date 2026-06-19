# Testing Practices

TDD, Chameleon Testing Philosophy, testing best practices.

---

## 1. Test-Driven Development (TDD)

**Red-Green-Refactor Cycle:**

**Red — Write Failing Test:**
1. Pick smallest behavior to implement
2. Write **one test** describing behavior
3. Test must fail for right reason (not compile error)
4. Run and confirm failure

```java
@Test
void should_return_empty_list_when_no_items_added() {
    ShoppingCart cart = new ShoppingCart();  // Arrange
    List<Product> items = cart.getItems();   // Act
    assertThat(items).isEmpty();             // Assert
}
```

**Green — Make It Pass:**
1. Write **simplest** code to pass test
2. Hardcoding values is fine
3. No logic without test
4. Run and confirm pass

**Refactor — Clean Up:**
1. Remove duplication (production + test code)
2. Improve naming and readability
3. Don't change behavior — tests stay green
4. Run all tests after every refactor

**TDD Rules:**
1. Never write production code before failing test
2. Write smallest test that forces next behavior
3. Write minimum code to pass — no more
4. Only refactor when all tests green
5. Run tests after every change
6. Commit after every green + refactor cycle

---

## 2. Test Structure

**Arrange-Act-Assert (AAA):**
```java
@Test
void should_calculate_total_price_when_multiple_items_present() {
    // Arrange — Set up test data and dependencies
    Product p1 = new Product("Laptop", 999.99);
    Product p2 = new Product("Mouse", 29.99);
    ShoppingCart cart = new ShoppingCart();
    cart.add(p1); cart.add(p2);

    // Act — Execute behavior
    double total = cart.calculateTotal();

    // Assert — Verify outcome
    assertThat(total).isEqualTo(1029.98);
}
```

**Given-When-Then (BDD Alternative):**
```java
@Test
void givenMultipleItems_whenCalculateTotal_thenReturnsSumOfPrices() {
    // Given, When, Then (same structure as AAA)
}
```

---

## 3. Test Naming

**Pattern:** `should_[expected_outcome]_when_[condition]`

**Examples:**
```java
should_add_item_when_list_is_empty()
should_throw_exception_when_item_is_null()
should_return_total_price_when_multiple_items_present()
should_return_discount_when_customer_is_premium()
should_reject_order_when_stock_insufficient()
```

**Alternative (BDD):** `given[Condition]_when[Action]_then[ExpectedOutcome]`

---

## 4. F.I.R.S.T. Principles

| Letter | Meaning | Description |
|--------|---------|-------------|
| **F** | Fast | Milliseconds, not seconds |
| **I** | Independent | No execution order dependency |
| **R** | Repeatable | Same result every time, any environment |
| **S** | Self-Validating | Pass/fail with no manual inspection |
| **T** | Timely | Written before production code (TDD) |

---

## 5. Chameleon Testing Philosophy

**Overview:** Configurable fake implementations instead of mocking frameworks. State-based stubbing for maintainable, refactoring-safe tests.

**Core Principles:**
1. Mock classes implement actual interface
2. Control behavior via `ChameleonTestBehavior` enum
3. Centralize test data in reusable class per service

**Three Behaviors:**
```java
public enum ChameleonTestBehavior {
    PASSING_TEST,       // Valid values (GREEN tests)
    FAILING_TEST,       // Invalid values (YELLOW tests)
    THROWS_EXCEPTIONS   // Throws exceptions (RED tests)
}
```

**Structure:**

**Enum:** `src/test/java/{base.package}/enums/ChameleonTestBehavior.java`

**Mock Class:**
```java
public class MockProductService implements ProductService {
    private final ChameleonTestBehavior behaviour;

    public MockProductService(ChameleonTestBehavior behaviour) {
        this.behaviour = behaviour;
    }

    @Override
    public Product findById(Long id) throws Exception {
        switch (behaviour) {
            case PASSING_TEST:
                return new Product(1L, "Test Product", 99.99);
            case FAILING_TEST:
                return new Product(null, "", -1.0);  // Invalid
            case THROWS_EXCEPTIONS:
                throw new Exception("Simulated exception");
            default:
                return null;
        }
    }

    @Override
    public List<Product> findAll() throws Exception {
        switch (behaviour) {
            case PASSING_TEST:
                return List.of(new Product(1L, "Product 1", 99.99), new Product(2L, "Product 2", 149.99));
            case FAILING_TEST:
                return Collections.emptyList();
            case THROWS_EXCEPTIONS:
                throw new Exception("Simulated exception");
            default:
                return Collections.emptyList();
        }
    }
}
```

**Mock Placement:** `src/test/java/{base.package}/mocking/Mock[ServiceName].java`

**Test Class:**
```java
class MockProductServiceTest {
    @Test
    void testPassingTestBehaviour() throws Exception {
        MockProductService service = new MockProductService(ChameleonTestBehavior.PASSING_TEST);
        Product result = service.findById(1L);
        assertNotNull(result); assertEquals(1L, result.getId());
    }

    @Test
    void testFailingTestBehaviour() throws Exception {
        MockProductService service = new MockProductService(ChameleonTestBehavior.FAILING_TEST);
        Product result = service.findById(1L);
        assertNull(result.getId()); assertTrue(result.getName().isEmpty());
    }

    @Test
    void testThrowsExceptionsBehaviour() {
        MockProductService service = new MockProductService(ChameleonTestBehavior.THROWS_EXCEPTIONS);
        assertThrows(Exception.class, () -> service.findById(1L));
    }
}
```

**When to Use:**
- ✅ Long-lived enterprise systems
- ✅ Complex DTOs with many fields
- ✅ Frequent refactoring
- ✅ Simulate infrastructure failures consistently
- ✅ Regulated environments requiring deterministic error handling
- ❌ Simple unit tests with minimal dependencies
- ❌ Need strict behavior verification (method called N times)
- ❌ Third-party libraries changing frequently

**Benefits:** Compile-time safety, centralized data, readable tests, low maintenance

---

## 6. JUnit 5 Conventions

**Annotations:**
| Purpose | Annotation |
|---------|-----------|
| Mark test | `@Test` |
| Display name | `@DisplayName("description")` |
| Group tests | `@Nested` |
| Parameterized | `@ParameterizedTest` + `@ValueSource` |
| Setup before each | `@BeforeEach` |
| Setup before all | `@BeforeAll` |
| Cleanup after | `@AfterEach` |

**AssertJ Assertions:**
```java
import static org.assertj.core.api.Assertions.*;

assertThat(actual).isEqualTo(expected);
assertThat(value).isNotNull();
assertThat(value).isNull();
assertThat(condition).isTrue();
assertThat(condition).isFalse();
assertThat(list).isEmpty();
assertThat(list).hasSize(3);
assertThat(list).contains(item1, item2);
assertThatThrownBy(() -> service.execute())
    .isInstanceOf(ValidationException.class)
    .hasMessage("Invalid input");
```

**Nested Tests:**
```java
class ShoppingCartTest {
    @Nested
    @DisplayName("when cart is empty")
    class WhenEmpty {
        @Test void should_return_zero_total() { }
        @Test void should_throw_exception_when_checkout() { }
    }

    @Nested
    @DisplayName("when cart has items")
    class WhenHasItems {
        @Test void should_calculate_total_correctly() { }
        @Test void should_apply_discount() { }
    }
}
```

---

## 7. Test Categories

**Unit Tests:**
- Single class in isolation
- Mock all dependencies
- Fast (milliseconds)
- No external resources (no DB, no network)

**Integration Tests:**
- Multiple components together
- Real dependencies where possible
- Test database interactions
- Slower (seconds)

**End-to-End Tests:**
- Complete user flows
- Real environment
- Full stack (UI → API → DB)
- Slowest (minutes)

---

## 8. Testing Anti-Patterns

❌ **Writing tests after production code** — Defeats TDD purpose
❌ **Testing implementation details** — Tests break on refactor
❌ **One assertion tests everything** — Hides failures
❌ **Test interdependence** — Tests depend on execution order
❌ **Ignoring failing tests** — `@Disabled("TODO: fix later")`

---

## 9. Best Practices Summary

1. **Red-Green-Refactor** — Never skip steps
2. **AAA structure** — Arrange, Act, Assert
3. **Meaningful names** — `should_[outcome]_when_[condition]`
4. **F.I.R.S.T. principles** — Fast, Independent, Repeatable, Self-Validating, Timely
5. **One behavior per test** — Single assertion focus
6. **Chameleon Testing** — For long-lived systems with complex DTOs
7. **AssertJ** — Fluent assertions
8. **Nested tests** — Group related test cases
9. **No interdependence** — Each test runs in isolation
10. **Commit on green** — After every successful refactor
