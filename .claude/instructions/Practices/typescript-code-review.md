# TypeScript Code Review Standards

TypeScript-specific standards. Read [code-review-practices.md](./code-review-practices.md) and [javascript-code-review.md](./javascript-code-review.md) first.

---

## 1. Type Safety

```typescript
// 🔴 CRITICAL — never use any
function processData(data: any) { return data.process(); }  // NEVER

// ✅ GOOD — explicit types
interface Data { process(): ProcessedResult; }
function processData(data: Data): ProcessedResult { return data.process(); }

// ✅ GOOD — unknown + type guard
function processData(data: unknown): ProcessedResult {
    if (isData(data)) return data.process();
    throw new Error('Invalid data');
}
function isData(value: unknown): value is Data {
    return typeof value === 'object' && value !== null && 'process' in value;
}
```

**Review Rule:** Flag `any` as 🔴 CRITICAL unless documented exception.

**tsconfig.json:**
```json
{
    "compilerOptions": {
        "strict": true,
        "noImplicitAny": true,
        "strictNullChecks": true,
        "strictFunctionTypes": true,
        "noUnusedLocals": true,
        "noUnusedParameters": true
    }
}
```

---

## 2. Interface vs Type

```typescript
// ✅ GOOD — interface for objects (extendable, declaration merging)
interface User { id: number; name: string; email: string; }
interface AdminUser extends User { permissions: string[]; }

// ✅ GOOD — type for unions/intersections/utilities
type Status = 'pending' | 'approved' | 'rejected';
type UserWithTimestamps = User & { createdAt: Date; updatedAt: Date; };
type PartialUser = Partial<User>;
```

**Review Rule:** `interface` for objects, `type` for everything else.

---

## 3. Type Annotations

```typescript
// ❌ BAD — inferred return
function getUser(id: number) { return userRepository.findById(id); }

// ✅ GOOD — explicit return type
function getUser(id: number): Promise<User | null> { return userRepository.findById(id); }

// ❌ BAD — unclear type
const users = [];  // Type: any[]

// ✅ GOOD — explicit type
const users: User[] = [];
```

**Review Rule:** All exported functions must have explicit return types.

---

## 4. Generics

```typescript
// ✅ GOOD — generic function
function getFirst<T>(items: T[]): T | undefined { return items[0]; }

// ✅ GOOD — constrained generic
interface Identifiable { id: number; }
function findById<T extends Identifiable>(items: T[], id: number): T | undefined {
    return items.find(item => item.id === id);
}
```

---

## 5. Type Guards

```typescript
// ✅ GOOD — type guard
function isUser(value: unknown): value is User {
    return typeof value === 'object' && value !== null && 
           'id' in value && 'name' in value && 'email' in value;
}

// ✅ GOOD — discriminated unions
type Result = { success: true; data: string } | { success: false; error: string };
function handleResult(result: Result) {
    if (result.success) console.log(result.data);
    else console.log(result.error);
}
```

---

## 6. Utility Types

```typescript
interface User { id: number; name: string; email: string; password: string; }

type PartialUser = Partial<User>;                          // All optional
type UserResponse = Pick<User, 'id' | 'name' | 'email'>;  // Select properties
type UserWithoutPassword = Omit<User, 'password'>;        // Exclude properties
type ReadonlyUser = Readonly<User>;                        // Immutable
type UserMap = Record<number, User>;                       // Key-value map
type RequiredUser = Required<PartialUser>;                 // All required

// Custom utilities
type NonNullableFields<T> = { [P in keyof T]: NonNullable<T[P]>; };
type DeepPartial<T> = { [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P]; };
```

---

## 7. Enums vs Union Types

```typescript
// 🟡 WARNING — enums problematic
enum UserStatus { Active = 'ACTIVE', Inactive = 'INACTIVE' }

// ✅ GOOD — union type
type UserStatus = 'ACTIVE' | 'INACTIVE' | 'SUSPENDED';

// With const for values
const USER_STATUS = { ACTIVE: 'ACTIVE', INACTIVE: 'INACTIVE', SUSPENDED: 'SUSPENDED' } as const;
type UserStatus = typeof USER_STATUS[keyof typeof USER_STATUS];
```

**Review Rule:** Prefer union types unless reverse mapping needed.

---

## 8. Null/Undefined Handling

```typescript
// ✅ GOOD — strictNullChecks: true
let name: string | null = null;
interface User { name: string; age?: number; }  // number | undefined

// 🟡 WARNING — non-null assertion (!)
const user = getUser(123)!;  // Dangerous!

// ✅ GOOD — explicit check
const user = getUser(123);
if (!user) throw new NotFoundError('User not found');

// ✅ GOOD — optional chaining
const email = user?.email;
```

**Review Rule:** Flag `!` as 🟡 WARNING unless justified.

---

## 9. Function Overloads

```typescript
// ✅ GOOD — overloads for different signatures
function parseValue(value: string): string;
function parseValue(value: number): number;
function parseValue(value: boolean): boolean;
function parseValue(value: string | number | boolean): string | number | boolean { return value; }
```

---

## 10. Class Property Initialization

```typescript
// ❌ ERROR — not initialized
class UserService {
    private repository: UserRepository;  // Error with strictPropertyInitialization
}

// ✅ GOOD — parameter property
class UserService { constructor(private repository: UserRepository) {} }

// ✅ GOOD — initialize at declaration
class UserService { private users: User[] = []; }

// 🟡 WARNING — definite assignment
class UserService { private repository!: UserRepository; }  // Avoid
```

---

## 11. TypeScript Security

```typescript
// 🔴 CRITICAL — trusting external data
app.post('/users', (req, res) => {
    const user: User = req.body;  // Unsafe cast!
});

// ✅ GOOD — validate with Zod
import { z } from 'zod';
const userSchema = z.object({
    id: z.number(),
    name: z.string().min(1).max(100),
    email: z.string().email(),
});
type User = z.infer<typeof userSchema>;

app.post('/users', (req, res) => {
    const result = userSchema.safeParse(req.body);
    if (!result.success) return res.status(400).json({ errors: result.error });
    const user: User = result.data;  // Safe!
});

// 🔴 CRITICAL — unsafe type assertion
const data = JSON.parse(jsonString) as User;  // No runtime validation!

// ✅ GOOD — validate at runtime
function parseUser(jsonString: string): User {
    const data = JSON.parse(jsonString);
    if (!isUser(data)) throw new ValidationError('Invalid user data');
    return data;
}
```

---

## 12. TypeScript Testing

```typescript
// ✅ GOOD — type-safe mock
interface UserRepository {
    findById(id: number): Promise<User | null>;
    save(user: User): Promise<User>;
}

const mockRepository: UserRepository = { findById: jest.fn(), save: jest.fn() };

test('should find user by id', async () => {
    const user = { id: 1, name: 'Alice', email: 'alice@example.com' };
    (mockRepository.findById as jest.Mock).mockResolvedValue(user);
    const result = await userService.findById(1);
    expect(result).toEqual(user);
});
```

---

## 13. Performance

```typescript
// ✅ GOOD — interface (faster compilation)
interface User { id: number; name: string; }
interface AdminUser extends User { permissions: string[]; }

// 🟡 WARNING — type with intersection (slower)
type AdminUser = User & { permissions: string[]; };

// ✅ GOOD — type imports (faster compilation, smaller bundle)
import type { User } from './types';
import { type User, createUser } from './types';

// 🟡 WARNING — complex recursive types
// Limit recursion depth or avoid
```

---

## 14. Code Review Checklist

**Type Safety:**
- [ ] No `any` (use `unknown` if necessary)
- [ ] `strict: true` in tsconfig.json
- [ ] All exported functions have return types
- [ ] No implicit `any` in function parameters

**Type Definitions:**
- [ ] Use `interface` for object shapes
- [ ] Use `type` for unions/intersections
- [ ] Generics used for reusable code
- [ ] Type guards for narrowing

**Null Safety:**
- [ ] `strictNullChecks: true`
- [ ] Explicit nullable types (`string | null`)
- [ ] Minimal use of `!` non-null assertions
- [ ] Optional chaining `?.` where appropriate

**Best Practices:**
- [ ] Prefer union types over enums
- [ ] Use utility types (`Partial`, `Pick`, `Omit`)
- [ ] No type assertions without validation
- [ ] Runtime validation for external data (Zod)

**Classes:**
- [ ] Properties initialized in constructor
- [ ] Parameter properties used for DI
- [ ] No `!` definite assignment without justification

**Performance:**
- [ ] Prefer `interface` in large codebases
- [ ] Use `type` imports for types only
- [ ] Avoid overly complex type computations

**Testing:**
- [ ] Mocks have correct types
- [ ] Test type guards
- [ ] No `any` in tests

**Severity:** 🔴 CRITICAL > 🟡 WARNING > 🔵 SUGGESTION
