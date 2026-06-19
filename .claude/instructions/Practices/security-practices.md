# Security Practices

OWASP Top 10, authentication, secrets management, secure coding.

---

## 1. Input Validation

**Always Validate and Sanitize:**
```python
# ❌ @app.post("/users")
#    def create_user(name: str, email: str): db.save(User(name=name, email=email))

# ✅ from pydantic import BaseModel, EmailStr, Field
#    class UserCreate(BaseModel):
#        name: str = Field(..., min_length=1, max_length=100, pattern=r'^[a-zA-Z\s]+$')
#        email: EmailStr
#    @app.post("/users")
#    def create_user(request: UserCreate): db.save(User(name=request.name, email=request.email))
```

**Whitelist Input:**
```typescript
// ❌ function updateStatus(status: string) { db.update({ status }); }
// ✅ type Status = 'active' | 'inactive' | 'suspended';
//    function updateStatus(status: Status) {
//        if (!['active', 'inactive', 'suspended'].includes(status)) throw new ValidationError('Invalid');
//        db.update({ status });
//    }
```

---

## 2. SQL Injection Prevention

```java
// 🔴 CRITICAL: String query = "SELECT * FROM users WHERE email = '" + email + "'";
// ✅ String query = "SELECT * FROM users WHERE email = :email";
//    entityManager.createNativeQuery(query, User.class).setParameter("email", email);
```

```python
# 🔴 CRITICAL: query = f"SELECT * FROM users WHERE email = '{email}'"
# ✅ query = "SELECT * FROM users WHERE email = %s"; cursor.execute(query, (email,))
```

```javascript
// 🔴 CRITICAL: const query = `SELECT * FROM users WHERE email = '${email}'`;
// ✅ const query = 'SELECT * FROM users WHERE email = ?'; db.query(query, [email]);
```

---

## 3. XSS Prevention

```javascript
// 🔴 CRITICAL: res.send(`<h1>Results for: ${query}</h1>`);  // User can inject script
// ✅ res.render('search', { query: req.query.q });  // Template engine escapes
// ✅ res.json({ query: req.query.q, results: [] });  // JSON safe
```

```python
# 🔴 CRITICAL: return f"<div>Welcome, {user.name}</div>"
# ✅ return render_template('welcome.html', name=user.name)
```

---

## 4. Authentication

**Never Store Plain Passwords:**
```python
# 🔴 CRITICAL: user.password = request.password
# ✅ from bcrypt import hashpw, gensalt, checkpw
#    user.password_hash = hashpw(request.password.encode(), gensalt())
#    is_valid = checkpw(password.encode(), user.password_hash)
```

```java
// ✅ @Bean public PasswordEncoder passwordEncoder() { return new BCryptPasswordEncoder(); }
//    String hashed = passwordEncoder.encode(plainPassword);
//    boolean matches = passwordEncoder.matches(plainPassword, hashed);
```

**Use JWT Securely:**
```typescript
// ✅ import jwt from 'jsonwebtoken';
//    const secret = process.env.JWT_SECRET;  // From environment
//    const token = jwt.sign({ userId: user.id, role: user.role }, secret, 
//                            { expiresIn: '1h', algorithm: 'HS256' });
//    const decoded = jwt.verify(token, secret) as JwtPayload;
```

**JWT Rules:**
- ✅ Store secret in environment variables
- ✅ Set expiration (1-24 hours)
- ✅ Include minimal claims (no sensitive data)
- ❌ Never store JWT in localStorage (use httpOnly cookies)

---

## 5. Authorization

**Check Permissions on Every Request:**
```python
# ❌ @app.get("/users/{user_id}")
#    def get_user(user_id: int): return db.get_user(user_id)  # Anyone can access

# ✅ @app.get("/users/{user_id}")
#    def get_user(user_id: int, current_user: User = Depends(get_current_user)):
#        if user_id != current_user.id and not current_user.is_admin:
#            raise HTTPException(status_code=403, detail="Forbidden")
#        return db.get_user(user_id)
```

**Prevent Mass Assignment:**
```typescript
// 🔴 CRITICAL: @Post('/users') createUser(@Body() user: User) { return this.userRepository.save(user); }

// ✅ class CreateUserDto { @IsString() name: string; @IsEmail() email: string; }
//    @Post('/users') createUser(@Body() dto: CreateUserDto) {
//        const user = new User(); user.name = dto.name; user.email = dto.email;
//        user.role = 'USER';  // Server controls role
//        return this.userRepository.save(user);
//    }
```

---

## 6. Secrets Management

**Never Hardcode Secrets:**
```python
# 🔴 CRITICAL: API_KEY = "sk_live_abc123xyz"
# ✅ import os; API_KEY = os.getenv("API_KEY")
#    if not API_KEY: raise ValueError("API_KEY not set")
```

**Use Secret Managers:**
```python
# ✅ AWS Secrets Manager
import boto3, json
def get_secret(secret_name: str) -> dict:
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])
```

**Secrets Rules:**
- ❌ No secrets in code, version control, logs
- ✅ Use environment variables (dev/test)
- ✅ Use secret managers (production)
- ✅ Rotate secrets regularly

---

## 7. HTTPS and TLS

```javascript
// ✅ Force HTTPS in production
app.use((req, res, next) => {
    if (process.env.NODE_ENV === 'production' && !req.secure)
        return res.redirect('https://' + req.headers.host + req.url);
    next();
});

// Use Helmet for security headers
import helmet from 'helmet';
app.use(helmet());
```

---

## 8. CORS Configuration

```python
# ❌ allow_origins=["*"]  # NEVER in production

# ✅ app.add_middleware(CORSMiddleware,
#     allow_origins=["https://app.example.com", "https://www.example.com"],
#     allow_credentials=True,
#     allow_methods=["GET", "POST", "PUT", "DELETE"],
#     allow_headers=["Authorization", "Content-Type"])
```

---

## 9. Rate Limiting

```javascript
// ✅ import rateLimit from 'express-rate-limit';
//    const limiter = rateLimit({ windowMs: 15 * 60 * 1000, max: 100 });
//    app.use('/api/', limiter);
//    
//    const authLimiter = rateLimit({ windowMs: 15 * 60 * 1000, max: 5 });  // 5 login attempts
//    app.use('/api/auth/login', authLimiter);
```

---

## 10. File Upload Security

```python
# ✅ Validate file uploads
ALLOWED_TYPES = {'image/jpeg', 'image/png', 'image/gif'}
MAX_SIZE = 5 * 1024 * 1024  # 5MB

async def upload_file(file: UploadFile):
    content = await file.read()
    if len(content) > MAX_SIZE: raise HTTPException(400, "File too large")
    
    mime_type = magic.from_buffer(content, mime=True)  # Check magic bytes, not extension
    if mime_type not in ALLOWED_TYPES: raise HTTPException(400, "Invalid type")
    
    safe_name = f"{uuid.uuid4()}.{mime_type.split('/')[1]}"
    Path(f"/secure/uploads/{safe_name}").write_bytes(content)  # Save outside webroot
```

---

## 11. Dependency Scanning

```bash
# Python: pip install safety; safety check
# JavaScript: npm audit; npm audit fix
# Java: mvn dependency-check:check
# Add to CI/CD
```

---

## 12. Security Headers

```javascript
// ✅ Helmet configuration
import helmet from 'helmet';
app.use(helmet({
    contentSecurityPolicy: { directives: { defaultSrc: ["'self'"], scriptSrc: ["'self'"] } },
    hsts: { maxAge: 31536000, includeSubDomains: true, preload: true },
}));
```

---

## 13. Logging Sensitive Data

```python
# ❌ logger.info(f"User login: {username}, password: {password}")
# ✅ logger.info(f"User login: {username}")
# ✅ logger.debug(f"API token: {auth_token[:8]}...")

# Never log: Passwords, API keys/tokens, Credit cards, SSN, PHI
```

---

## 14. Error Messages

```python
# ❌ except Exception as e: return {"error": str(e), "stack": traceback.format_exc()}
# ✅ except Exception as e: logger.exception("Failed"); return {"error": "Error occurred. Contact support."}
# ✅ except ValidationError as e: return {"error": "Invalid input", "details": e.errors()}
```

---

## 15. Security Checklist

**Input & Output:**
- [ ] All user input validated with whitelist
- [ ] All output escaped (XSS prevention)
- [ ] Parameterized queries (SQL injection prevention)
- [ ] File uploads validated (type, size, content)

**Authentication & Authorization:**
- [ ] Passwords hashed with bcrypt/argon2
- [ ] JWT tokens expire within 24 hours
- [ ] Authorization checked on every endpoint
- [ ] No mass assignment vulnerabilities

**Secrets & Configuration:**
- [ ] No hardcoded secrets in code
- [ ] Environment variables for configuration
- [ ] Secrets rotated regularly
- [ ] No secrets in logs or error messages

**Network Security:**
- [ ] HTTPS enforced in production
- [ ] CORS properly configured (no wildcards)
- [ ] Security headers configured (Helmet)
- [ ] Rate limiting on all endpoints

**Dependencies:**
- [ ] Dependency scanning in CI/CD
- [ ] Regular updates for security patches
- [ ] No known vulnerabilities

**Error Handling:**
- [ ] Generic error messages to users
- [ ] Detailed errors logged server-side
- [ ] No stack traces exposed

**Monitoring:**
- [ ] Failed login attempts monitored
- [ ] Unusual activity patterns detected
- [ ] Security events logged
- [ ] Alerts configured for incidents

---

## OWASP Top 10 Coverage

1. **Broken Access Control** — Authorization checks on every request
2. **Cryptographic Failures** — HTTPS, password hashing, encrypted storage
3. **Injection** — Parameterized queries, input validation
4. **Insecure Design** — Security by design, threat modeling
5. **Security Misconfiguration** — Secure defaults, security headers
6. **Vulnerable Components** — Dependency scanning, regular updates
7. **Authentication Failures** — Strong passwords, MFA, rate limiting
8. **Data Integrity Failures** — Digital signatures, checksums
9. **Logging Failures** — Comprehensive logging (no sensitive data)
10. **Server-Side Request Forgery** — Validate/sanitize URLs, whitelist domains
