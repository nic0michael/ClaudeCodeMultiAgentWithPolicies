# SQL Standards

## Overview
Database schema design, query optimization, and SQL best practices.

---

## 1. Naming Conventions

### Tables
```sql
-- ✅ GOOD: Plural nouns, snake_case
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL
);

-- ❌ BAD: Singular, camelCase, unclear
CREATE TABLE User (
    userId INT,
    emailAddress VARCHAR(255)
);
```

### Columns
```sql
-- ✅ GOOD: snake_case, descriptive
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ❌ BAD: Abbreviated, inconsistent
CREATE TABLE products (
    prodId INT,
    name VARCHAR(255),
    price DECIMAL(10, 2),
    qty INT,
    active BIT
);
```

### Indexes and Constraints
```sql
-- ✅ GOOD: Descriptive names with table prefix
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_created_at ON orders(created_at);

ALTER TABLE orders
    ADD CONSTRAINT fk_orders_user_id FOREIGN KEY (user_id) REFERENCES users(id);

ALTER TABLE order_items
    ADD CONSTRAINT fk_order_items_order_id FOREIGN KEY (order_id) REFERENCES orders(id),
    ADD CONSTRAINT fk_order_items_product_id FOREIGN KEY (product_id) REFERENCES products(id);

-- ❌ BAD: Auto-generated names
CREATE INDEX index1 ON users(email);
ALTER TABLE orders ADD CONSTRAINT FK_823742 FOREIGN KEY (user_id) REFERENCES users(id);
```

---

## 2. Schema Design

### Primary Keys
```sql
-- ✅ GOOD: Auto-incrementing surrogate key
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(50) NOT NULL UNIQUE
);

-- ✅ GOOD: UUID for distributed systems
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE
);

-- ❌ BAD: Natural key as primary (email can change)
CREATE TABLE users (
    email VARCHAR(255) PRIMARY KEY,
    username VARCHAR(50)
);
```

### Foreign Keys
```sql
-- ✅ GOOD: Foreign keys with ON DELETE behavior
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    CONSTRAINT fk_orders_user_id FOREIGN KEY (user_id) 
        REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,
    CONSTRAINT fk_audit_logs_user_id FOREIGN KEY (user_id) 
        REFERENCES users(id) ON DELETE SET NULL
);

-- ❌ BAD: No foreign key constraint
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER  -- No constraint, orphaned records possible
);
```

### Normalization
```sql
-- ✅ GOOD: Normalized (3NF)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    country_id INTEGER NOT NULL,
    CONSTRAINT fk_users_country_id FOREIGN KEY (country_id) REFERENCES countries(id)
);

CREATE TABLE countries (
    id SERIAL PRIMARY KEY,
    code CHAR(2) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL
);

-- ❌ BAD: Denormalized (country_name duplicated)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    country_code CHAR(2),
    country_name VARCHAR(100)  -- Redundant, can become inconsistent
);
```

### Timestamps
```sql
-- ✅ GOOD: created_at and updated_at on all tables
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Trigger to auto-update updated_at (PostgreSQL)
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_products_updated_at
    BEFORE UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

---

## 3. Indexing Strategy

### Index Common Query Patterns
```sql
-- ✅ GOOD: Index foreign keys
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);

-- ✅ GOOD: Index WHERE clause columns
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_orders_status ON orders(status);

-- ✅ GOOD: Composite index for multi-column queries
CREATE INDEX idx_orders_user_id_created_at ON orders(user_id, created_at);

-- ✅ GOOD: Partial index for filtered queries
CREATE INDEX idx_active_products ON products(name) WHERE is_active = TRUE;
```

### Avoid Over-Indexing
```sql
-- ❌ BAD: Too many indexes slow down INSERT/UPDATE
CREATE INDEX idx1 ON users(email);
CREATE INDEX idx2 ON users(username);
CREATE INDEX idx3 ON users(created_at);
CREATE INDEX idx4 ON users(is_active);
CREATE INDEX idx5 ON users(email, username);
CREATE INDEX idx6 ON users(email, created_at);
-- 6 indexes on one table is excessive
```

---

## 4. Query Optimization

### Use Parameterized Queries (Prevent SQL Injection)
```sql
-- ✅ GOOD: Parameterized query (safe)
-- Java/JDBC
PreparedStatement ps = conn.prepareStatement(
    "SELECT * FROM users WHERE email = ?"
);
ps.setString(1, email);

-- Python/psycopg2
cursor.execute(
    "SELECT * FROM users WHERE email = %s",
    (email,)
)

-- ❌ BAD: String concatenation (SQL injection risk)
String query = "SELECT * FROM users WHERE email = '" + email + "'";
```

### Avoid SELECT *
```sql
-- ✅ GOOD: Select only needed columns
SELECT id, email, username FROM users WHERE id = 123;

-- ❌ BAD: Select all columns (wasteful)
SELECT * FROM users WHERE id = 123;
```

### Use JOINs Instead of Multiple Queries
```sql
-- ✅ GOOD: Single query with JOIN
SELECT 
    u.id,
    u.email,
    o.id AS order_id,
    o.total
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE u.id = 123;

-- ❌ BAD: N+1 query problem
-- Query 1: SELECT * FROM users WHERE id = 123
-- Query 2: SELECT * FROM orders WHERE user_id = 123
```

### Use LIMIT for Pagination
```sql
-- ✅ GOOD: Pagination with LIMIT/OFFSET
SELECT id, name, created_at
FROM products
ORDER BY created_at DESC
LIMIT 20 OFFSET 40;  -- Page 3 (20 per page)

-- ❌ BAD: Fetch all rows
SELECT * FROM products;  -- Millions of rows
```

### Avoid Functions on Indexed Columns
```sql
-- ❌ BAD: Function on indexed column (index not used)
SELECT * FROM users WHERE LOWER(email) = 'alice@example.com';

-- ✅ GOOD: Use functional index or store lowercase
CREATE INDEX idx_users_email_lower ON users(LOWER(email));

-- OR store email in lowercase and query directly
SELECT * FROM users WHERE email = 'alice@example.com';
```

---

## 5. Transactions

### Use Transactions for Multi-Step Operations
```sql
-- ✅ GOOD: Transaction ensures atomicity
BEGIN;

INSERT INTO orders (user_id, total) VALUES (123, 99.99);
INSERT INTO order_items (order_id, product_id, quantity) 
    VALUES (LASTVAL(), 456, 2);
UPDATE products SET stock_quantity = stock_quantity - 2 
    WHERE id = 456;

COMMIT;

-- ❌ BAD: No transaction (partial success possible)
INSERT INTO orders (user_id, total) VALUES (123, 99.99);
-- If this fails, order exists but no items
INSERT INTO order_items (order_id, product_id, quantity) VALUES (LASTVAL(), 456, 2);
```

### Transaction Isolation
```sql
-- ✅ GOOD: Set isolation level explicitly
BEGIN TRANSACTION ISOLATION LEVEL READ COMMITTED;

SELECT stock_quantity FROM products WHERE id = 456 FOR UPDATE;
-- Lock row to prevent concurrent updates

UPDATE products SET stock_quantity = stock_quantity - 1 WHERE id = 456;

COMMIT;
```

---

## 6. Constraints

### Use NOT NULL When Appropriate
```sql
-- ✅ GOOD: NOT NULL for required fields
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    username VARCHAR(50) NOT NULL,
    bio TEXT  -- Optional, allow NULL
);

-- ❌ BAD: Everything nullable
CREATE TABLE users (
    id SERIAL,
    email VARCHAR(255),
    username VARCHAR(50)
);
```

### Use CHECK Constraints
```sql
-- ✅ GOOD: CHECK constraint for data validation
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
    stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0)
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    age INTEGER CHECK (age >= 18 AND age <= 120)
);
```

### Use UNIQUE Constraints
```sql
-- ✅ GOOD: UNIQUE constraint on natural keys
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(50) NOT NULL UNIQUE
);

-- ✅ GOOD: Composite UNIQUE constraint
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    UNIQUE (order_id, product_id)  -- Prevent duplicate items in order
);
```

---

## 7. Enum Columns

### Use VARCHAR with CHECK Constraint
```sql
-- ✅ GOOD: VARCHAR with CHECK (easy to add new values)
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    status VARCHAR(20) NOT NULL CHECK (status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ✅ GOOD: Use ENUM type (PostgreSQL)
CREATE TYPE order_status AS ENUM ('pending', 'paid', 'shipped', 'delivered', 'cancelled');

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    status order_status NOT NULL DEFAULT 'pending'
);

-- ❌ BAD: Store as integer (unreadable)
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    status INTEGER  -- What does 3 mean?
);
```

---

## 8. Soft Deletes

### Use deleted_at Column
```sql
-- ✅ GOOD: Soft delete with deleted_at
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    deleted_at TIMESTAMP NULL
);

-- Query active users
SELECT * FROM users WHERE deleted_at IS NULL;

-- Soft delete
UPDATE users SET deleted_at = CURRENT_TIMESTAMP WHERE id = 123;

-- Restore
UPDATE users SET deleted_at = NULL WHERE id = 123;

-- ❌ BAD: Boolean flag (loses delete timestamp)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE
);
```

---

## 9. Migration Best Practices

### Version-Controlled Migrations
```sql
-- V1__create_users_table.sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- V2__add_username_to_users.sql
ALTER TABLE users ADD COLUMN username VARCHAR(50);
UPDATE users SET username = SUBSTRING(email FROM 1 FOR POSITION('@' IN email) - 1);
ALTER TABLE users ALTER COLUMN username SET NOT NULL;
CREATE UNIQUE INDEX idx_users_username ON users(username);

-- V3__create_orders_table.sql
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    total DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_orders_user_id FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### Never Modify Committed Migrations
```sql
-- ❌ BAD: Editing V1__create_users_table.sql after it's deployed

-- ✅ GOOD: Create new migration V4__add_phone_to_users.sql
ALTER TABLE users ADD COLUMN phone VARCHAR(20);
```

### Backward-Compatible Changes
```sql
-- ✅ GOOD: Add column with default (no downtime)
ALTER TABLE users ADD COLUMN phone VARCHAR(20) DEFAULT NULL;

-- ✅ GOOD: Make column nullable first, then remove later
-- Step 1 (V5)
ALTER TABLE users ALTER COLUMN middle_name DROP NOT NULL;
-- Step 2 (V6, after code deployed)
ALTER TABLE users DROP COLUMN middle_name;

-- ❌ BAD: Drop column immediately (breaks running code)
ALTER TABLE users DROP COLUMN email;
```

---

## 10. Performance Monitoring

### Use EXPLAIN to Analyze Queries
```sql
-- Check query plan
EXPLAIN ANALYZE
SELECT u.email, COUNT(o.id) AS order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.email;

-- Look for:
-- ✅ GOOD: "Index Scan" or "Index Only Scan"
-- ❌ BAD: "Seq Scan" on large tables
-- ❌ BAD: "Nested Loop" with large datasets
```

### Slow Query Log
```sql
-- PostgreSQL: Enable slow query logging
-- postgresql.conf
log_min_duration_statement = 1000  -- Log queries > 1 second

-- MySQL: Enable slow query log
-- my.cnf
slow_query_log = 1
long_query_time = 1
```

---

## 11. Security

### Principle of Least Privilege
```sql
-- ✅ GOOD: Read-only user for reporting
CREATE USER reporting_user WITH PASSWORD 'secure_password';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO reporting_user;

-- ✅ GOOD: Application user with limited permissions
CREATE USER app_user WITH PASSWORD 'secure_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON users, orders, products TO app_user;

-- ❌ BAD: Application uses superuser
-- GRANT ALL PRIVILEGES ON DATABASE mydb TO app_user;
```

### Never Store Passwords in Plain Text
```sql
-- ✅ GOOD: Store hashed password (hash in application)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL  -- bcrypt hash
);

-- ❌ BAD: Plain text password
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255),
    password VARCHAR(255)  -- NEVER do this
);
```

---

## 12. Common Patterns

### Audit Trail
```sql
-- ✅ GOOD: Audit table with who/when
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(50) NOT NULL,
    record_id INTEGER NOT NULL,
    action VARCHAR(10) NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
    old_values JSONB,
    new_values JSONB,
    changed_by INTEGER,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_audit_logs_changed_by FOREIGN KEY (changed_by) REFERENCES users(id)
);
```

### Lookup Tables
```sql
-- ✅ GOOD: Lookup table for countries
CREATE TABLE countries (
    id SERIAL PRIMARY KEY,
    code CHAR(2) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL
);

INSERT INTO countries (code, name) VALUES
    ('US', 'United States'),
    ('CA', 'Canada'),
    ('GB', 'United Kingdom');

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    country_id INTEGER NOT NULL,
    CONSTRAINT fk_users_country_id FOREIGN KEY (country_id) REFERENCES countries(id)
);
```

---

## Remember

1. **snake_case for all database objects** — tables, columns, indexes
2. **Parameterized queries always** — prevent SQL injection
3. **Index foreign keys and WHERE columns** — improve query performance
4. **Use transactions for multi-step operations** — ensure atomicity
5. **NOT NULL for required fields** — enforce data integrity
6. **Soft deletes with deleted_at** — preserve audit trail
7. **Version-controlled migrations** — track schema changes
8. **Use EXPLAIN to analyze queries** — identify slow queries
9. **Principle of least privilege** — limit database permissions
10. **Never store passwords in plain text** — hash with bcrypt
