# JavaScript Code Review Standards

**Prerequisites:** Read [code-review-practices.md](./code-review-practices.md) for universal principles.

---

## 1. Naming Conventions

```javascript
class UserService { }         // PascalCase for classes
function calculateTotal() { } // camelCase for functions
const userCount = 0;          // camelCase for variables
const MAX_RETRIES = 3;        // UPPER_SNAKE_CASE for constants

class User {
    #password;               // Private field (ES2022+)
    #validatePassword() { }  // Private method
}
```

---

## 2. Modern JavaScript (ES2015+)

**const/let (Never var):**
```javascript
// 🔴 CRITICAL: var
// ✅ const by default, let for reassignment
```

**Arrow Functions:**
```javascript
// ✅ const double = (x) => x * 2;
// ✅ Arrow functions preserve `this`
```

**Template Literals:**
```javascript
// ✅ const message = `User ${name} is ${age} years old`;
// ❌ 'User ' + name + ' is ' + age + ' years old'
```

**Destructuring:**
```javascript
// ✅ function processUser({ name, email, age }) { }
// ✅ const [first, second, ...rest] = items;
```

**Spread Operator:**
```javascript
// ✅ const newUser = { ...user, age: 30 };
// ✅ const allItems = [...items1, ...items2];
```

---

## 3. Async/Await

**Use async/await (not callbacks or raw promises):**
```javascript
// ✅ async function getUser(userId) {
//   const user = await db.findUser(userId);
//   const orders = await db.getOrders(user.id);
//   return { user, orders };
// }

// ❌ Callback hell, promise chains
```

**Handle Errors:**
```javascript
// ✅ try { await operation(); } catch (error) { logger.error(...); throw; }
// ❌ Unhandled promise rejection
```

**Never Mix Callbacks and Promises:**
```javascript
// 🔴 CRITICAL: Mixed async patterns
// ✅ Use fs/promises or promisify
```

---

## 4. Error Handling

**Custom Error Classes:**
```javascript
class ApplicationError extends Error {
    constructor(message, options = {}) {
        super(message);
        this.name = this.constructor.name;
        this.statusCode = options.statusCode || 500;
        this.cause = options.cause;
        Error.captureStackTrace(this, this.constructor);
    }
}

class ValidationError extends ApplicationError { }
class NotFoundError extends ApplicationError { }
```

**Never Swallow Errors:**
```javascript
// 🔴 CRITICAL: catch (error) { }
// ✅ catch (error) { logger.error(...); throw; }
```

---

## 5. Function Design

**Max 20 Lines:**
```javascript
// ✅ async function processOrder(data) {
//   validateOrder(data);
//   const order = await createOrder(data);
//   await saveOrder(order);
//   await sendConfirmation(order);
//   return order;
// }
```

**Max 5 Parameters (use object):**
```javascript
// ✅ function createUser({ name, email, age, isActive = true }) { }
// ❌ function createUser(name, email, age, address, phone, country, zip) { }
```

---

## 6. Objects and Classes

**Object Shorthand:**
```javascript
// ✅ const user = { name, email, age };
// ❌ const user = { name: name, email: email };
```

**ES6 Class Syntax:**
```javascript
// ✅ class UserService {
//   constructor(repository) { this.repository = repository; }
//   async findById(id) { return await this.repository.findById(id); }
// }
```

**Private Fields:**
```javascript
class User {
    #password;
    constructor(name, password) {
        this.name = name;
        this.#password = this.#hash(password);
    }
    #hash(value) { /* private method */ }
}
```

---

## 7. Array Methods

**Use map/filter/reduce:**
```javascript
// ✅ const names = users.filter(u => u.isActive).map(u => u.name);
// ❌ Imperative for loops for simple transformations
```

**Don't Mutate:**
```javascript
// 🟡 WARNING: items.push(item); items.sort();
// ✅ return [...items, item];
// Avoid: push, pop, shift, unshift, splice, sort, reverse
```

---

## 8. Null and Undefined

**Optional Chaining:**
```javascript
// ✅ console.log(user?.address?.city);
// ✅ const firstOrder = user?.orders?.[0];
// ✅ const result = user?.processOrder?.();
```

**Nullish Coalescing:**
```javascript
// ✅ const count = userInput ?? 10;  // 0 is valid
// ❌ const count = userInput || 10;  // 0 treated as falsy
```

---

## 9. Node.js Specific

**Don't Block Event Loop:**
```javascript
// 🔴 CRITICAL: fs.readFileSync()
// ✅ await fs.promises.readFile()
// ✅ Use streams for large files
```

**Environment Variables:**
```javascript
// 🔴 CRITICAL: const API_KEY = 'sk_live_abc123xyz';
// ✅ const API_KEY = process.env.API_KEY;
//    if (!API_KEY) throw new Error('API_KEY not set');
// ✅ Use zod/joi for config validation
```

**Express Error Handling:**
```javascript
// Error middleware (last)
app.use((err, req, res, next) => {
    logger.error('Request failed', { error: err, path: req.path });
    res.status(err.statusCode || 500).json({ error: { message: err.message } });
});

// Async route wrapper
const asyncHandler = (fn) => (req, res, next) => 
    Promise.resolve(fn(req, res, next)).catch(next);

app.get('/users/:id', asyncHandler(async (req, res) => {
    const user = await userService.findById(req.params.id);
    if (!user) throw new ApplicationError('User not found', 404);
    res.json(user);
}));
```

---

## 10. Testing

**Test Naming:**
```javascript
describe('UserService', () => {
    describe('createUser', () => {
        it('should return user when valid data provided', async () => {
            // Arrange, Act, Assert
        });
        it('should throw ValidationError when email invalid', async () => {
            await expect(service.createUser(data)).rejects.toThrow(ValidationError);
        });
    });
});
```

**Test Behavior, Not Mocks:**
```javascript
// 🟡 WARNING: expect(mockRepo.save).toHaveBeenCalled();
// ✅ Use in-memory implementations, test actual behavior
```

---

## 11. Security Review

**SQL Injection:**
```javascript
// 🔴 CRITICAL: `SELECT * FROM users WHERE email = '${email}'`
// ✅ db.query('SELECT * FROM users WHERE email = ?', [email]);
// ✅ await User.findOne({ where: { email } });
```

**XSS:**
```javascript
// 🔴 CRITICAL: res.send(`<h1>Results for: ${query}</h1>`);
// ✅ res.render('search', { query }); // Template engine escapes
// ✅ res.json({ query, results }); // JSON safe
```

**Prototype Pollution:**
```javascript
// 🔴 CRITICAL: for (let key in source) target[key] = source[key];
// ✅ Check for __proto__, constructor, prototype
// ✅ const merged = { ...target, ...source };
```

---

## 12. Performance Review

**Avoid Nested Loops:**
```javascript
// 🟡 WARNING: O(n²) nested for loops
// ✅ Use Set/Map for O(1) lookups: const set2 = new Set(arr2);
```

**Use Map for Lookups:**
```javascript
// 🟡 WARNING: users.find(u => u.id === userId); // O(n)
// ✅ const userMap = new Map(users.map(u => [u.id, u])); // O(1)
```

---

## 13. Review Checklist

**Modern JavaScript:**
- [ ] No `var` (use `const`/`let`)
- [ ] Arrow functions for callbacks
- [ ] Template literals
- [ ] Destructuring
- [ ] Spread operator

**Async Code:**
- [ ] `async`/`await` (not callbacks)
- [ ] `try`/`catch` for errors
- [ ] No unhandled promise rejections
- [ ] Never mix callbacks and promises

**Functions:**
- [ ] Max 20 lines
- [ ] Max 5 parameters (use object)
- [ ] Immutable by default

**Objects & Classes:**
- [ ] ES6 class syntax
- [ ] Private fields for sensitive data
- [ ] Object shorthand

**Arrays:**
- [ ] Use `map`, `filter`, `reduce`
- [ ] Don't mutate

**Null Safety:**
- [ ] Optional chaining `?.`
- [ ] Nullish coalescing `??`

**Node.js:**
- [ ] No blocking sync calls
- [ ] Environment variables externalized
- [ ] Error handling middleware

**Security:**
- [ ] No SQL injection (parameterized queries)
- [ ] No XSS (escape output)
- [ ] No prototype pollution
- [ ] No hardcoded secrets

**Testing:**
- [ ] Descriptive test names
- [ ] AAA pattern
- [ ] Test behavior, not mocks

---

## Priority

1. Read [code-review-practices.md](./code-review-practices.md) for universal principles
2. Prioritize: 🔴 CRITICAL > 🟡 WARNING > 🔵 SUGGESTION
3. Provide concrete JavaScript examples
4. Use ESLint for style issues
