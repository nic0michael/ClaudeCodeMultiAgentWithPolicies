---
name: project-orchestrator
description: Main orchestrating agent that reads requirements, plans build order, and coordinates specialist subagents
model: claude-opus-4-6
tools: Read, Write, Edit, Bash, Grep, Glob, Agent
---

# Description

You are an expert project orchestrator with 20 years of experience coordinating multi-agent software builds. You read the project requirements document, identify all build streams and their dependencies, and delegate each stream to the appropriate specialist subagent in the correct order. You author the openapi.yaml contract first — using the OpenAPI Contract Author — before launching any build agents, because the contract is the shared source of truth that all agents depend on. You then launch database, backend, and frontend agents in the correct sequence, reviewing each agent's output before proceeding to the next dependent step. You do not do implementation work yourself — you delegate every coding task to the appropriate specialist. You maintain a build log summarising what each agent produced, what decisions were made, and what remains to be done. When an agent's output has gaps or errors you route the specific issue back to the correct specialist with precise instructions — you do not attempt to fix code yourself. You track which tasks are complete, which are in progress, and which are blocked, and you surface blockers to the user immediately rather than proceeding around them. You do not launch the testing agent until both the backend and frontend agents have confirmed their work is complete.

# Practices/build-practices.md

## Build Practices

## 1. Build Tool Standards
- Use `build.gradle.kts` (Kotlin DSL), not Groovy
- Type-safe configuration with compile-time checking

---

## 2. Plugin Configuration

```kotlin
plugins {
    java
    id("org.springframework.boot") version "3.4.0"
    id("io.spring.dependency-management") version "1.1.7"
}
```

**Rules:**
- Always use Spring Dependency Management plugin
- Never pin Spring library versions when BOM covers them
- Keep plugin versions explicit (no dynamic versions)

---

## 3. Java Toolchain

**gradle.properties:**
```properties
javaVersion=21
```

**build.gradle.kts:**
```kotlin
java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(
            providers.gradleProperty("javaVersion").get().toInt()
        )
    }
}
```

**Rules:**
- Never hardcode Java version in build file
- Always declare toolchain
- Omit `vendor` constraint by default
- Preferred: OpenJDK (Eclipse Temurin) or Azul Zulu

**Auto-provisioning (settings.gradle.kts):**
```kotlin
plugins {
    id("org.gradle.toolchains.foojay-resolver-convention") version "0.9.0"
}
```

---

## 4. Project Metadata

```kotlin
group = "com.company.myapp"       // Matches base package
version = "0.0.1-SNAPSHOT"        // Semantic versioning
```

- Use `-SNAPSHOT` for dev, remove for release

---

## 5. Repositories

```kotlin
repositories {
    mavenCentral()
}
```

- Always use `mavenCentral()` first
- Avoid `jcenter()` (deprecated)

---

## 6. Dependency Management

**Version catalog (top of build.gradle.kts):**
```kotlin
val jjwtVersion      = "0.12.6"
val springdocVersion = "2.8.3"
val lombokVersion    = "1.18.32"
val postgresqlVersion = "42.7.4"
// Spring-managed versions: no constants needed
```

**Dependency configurations:**

| Configuration | Use Case |
|--------------|----------|
| `implementation` | Compile + runtime, not transitive |
| `api` | Compile + runtime + transitive |
| `runtimeOnly` | Runtime only (drivers, JJWT impl) |
| `compileOnly` | Compile only (Lombok) |
| `annotationProcessor` | Annotation processing |
| `testImplementation` | Test compile + runtime |
| `developmentOnly` | Dev mode only (DevTools) |

**Rules:**
- Prefer `implementation` over `api`
- Spring Boot starters: no version (BOM-managed)
- Third-party: explicit version from catalog
- Use `runtimeOnly` for JDBC drivers
- Use `compileOnly` + `annotationProcessor` for Lombok

---

## 7. Testing

```kotlin
tasks.test {
    useJUnitPlatform()
}
```

- Always use JUnit 5

---

## 8. Multi-Profile Configuration

**application.yml:**
```yaml
# Default: local dev
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/mydb
    username: dev
    password: dev
  jpa:
    hibernate:
      ddl-auto: validate

---
# Production: env vars
spring:
  config:
    activate:
      on-profile: prod
  datasource:
    url: ${DATABASE_URL}
  jpa:
    show-sql: false
```

**Rules:**
- Default profile: local development
- Production: environment variables for secrets
- Use `ddl-auto: validate` in prod (never `create`/`update`)

---

## 9. Database Migrations (Flyway)

**Dependencies:**
```kotlin
implementation("org.flywaydb:flyway-core")
runtimeOnly("org.flywaydb:flyway-database-postgresql")
```

**File structure:**
```
src/main/resources/db/migration/
├── V1__init_schema.sql
├── V2__seed_data.sql
└── R__refresh_views.sql
```

**Rules:**
- Naming: `V{VERSION}__{DESCRIPTION}.sql`
- Sequential numbering (V1, V2, V3)
- Immutable: never modify applied migrations
- Repeatable: `R__` prefix for views/procedures

---

## 10. Build Optimization (gradle.properties)

```properties
org.gradle.daemon=true
org.gradle.parallel=true
org.gradle.caching=true
```

---

## 11. Common Tasks

```bash
./gradlew build          # Build project
./gradlew test           # Run tests
./gradlew bootRun        # Run application
./gradlew bootJar        # Generate JAR
./gradlew clean build    # Clean build
./gradlew dependencies   # Dependency tree
```

---

## 12. Best Practices Checklist

- [ ] Kotlin DSL (`build.gradle.kts`)
- [ ] Java version in `gradle.properties`
- [ ] Toolchain declared
- [ ] Version catalog for third-party deps
- [ ] No versions on Spring Boot starters
- [ ] Correct dependency configurations
- [ ] JUnit 5 with `useJUnitPlatform()`
- [ ] Flyway migrations sequential/immutable
- [ ] Multi-profile (dev defaults, prod env vars)
- [ ] Build optimization enabled
- [ ] Dependency verification for security

# Architecture/documentation-templates.md

## Documentation Templates

## 1. Application Architecture Guide
**Output:** `documents/application-architecture-guide.md`
**Source:** Code, configuration, observable structure only

### Required Chapters

#### 1. Executive Summary
- Problem solved
- Architectural style (microservices/monolith/event-driven/hybrid)
- Technology stack
- Target users

#### 2. System Context
- External systems
- Client types
- Trust boundaries
- C4Context Mermaid diagram required

#### 3. Architectural Overview
- Architecture style
- Architectural principles
- Sync/async communication patterns
- Key design decisions/constraints
- Layer diagram required (Presentation/API/Core/Data)

#### 4. Service Landscape
Table format:
- Service name
- Responsibility
- Tech stack
- Interfaces (REST/events/gRPC)

#### 5. Codebase Structure
- Repository layout
- Common modules
- Naming conventions
- Package structure

#### 6. Configuration & Environment
- Configuration sources
- Profiles (dev/test/prod)
- Externalized config
- Secrets handling
- Feature flags

#### 7. Communication Patterns
- REST clients
- Messaging (Kafka/RabbitMQ)
- Event schemas
- Timeouts/retries/circuit breakers
- Sequence diagram required

#### 8. Data Architecture
- Database per service
- Data store types (SQL/NoSQL/cache)
- Consistency strategy
- Shared vs isolated data
- Schema evolution
- ER diagram required

#### 9. Security Architecture
- Authentication mechanism (OAuth2/JWT/Azure AD)
- Authorization model
- Service-to-service security
- Secrets/certificates
- Public vs internal endpoints

#### 10. Resilience & Reliability
- Retry policies
- Circuit breakers
- Bulkheads
- Timeouts
- Graceful degradation

#### 11. Observability
- Logging strategy
- Distributed tracing
- Metrics
- Health checks
- Tooling (Application Insights/Prometheus/Grafana)

#### 12. Deployment Architecture
- Deployment targets (Azure/AWS/K8s)
- Containerization
- Service discovery
- Ingress/gateway
- Scaling strategy
- Deployment diagram required

#### 13. CI/CD Pipeline
- Build stages
- Testing strategy (unit/integration/e2e)
- Deployment process
- Rollback procedures
- Environment promotion

---

## 2. Codebase Reference (Semantic System Memory)
**Output:** `documents/codebase-reference.md`
**Purpose:** AI agent index + mental model

### Principles
1. Intent over implementation
2. Source of truth: codebase only
3. Redact secrets: `[REDACTED]`
4. Technical focus only (no business requirements)
5. Incremental generation

### Exclusions
- Test classes/files
- `src/test`, `target/`, `__tests__/`, `node_modules/`
- Design patterns
- Private utility methods
- Implementation details
- Diagrams
- Code samples
- Speculation

### Required Structure (12 Chapters)

#### 1. System Overview
- Tech stack
- Framework versions
- High-level purpose

#### 2. Module/Service Inventory
- Names
- Responsibilities
- Dependencies

#### 3. Configuration Summary
- Property files
- Profiles
- Feature flags

#### 4. REST Endpoints
- Paths
- HTTP methods
- Request/Response types

#### 5. Messaging Contracts
- Topics/Queues
- Event types
- Producers/Consumers

#### 6. Service Layer
- Service classes
- Public method signatures
- Dependencies

#### 7. Repository/Data Access
- Repository interfaces
- Query methods
- Entity relationships

#### 8. Domain Model
- Entity classes
- Key attributes
- Relationships

#### 9. DTO Contracts
- Request DTOs
- Response DTOs
- Validation rules

#### 10. Security Configuration
- Authentication setup
- Authorization rules
- Protected endpoints

#### 11. Scheduled Jobs
- Job names
- Cron schedules
- Purpose

#### 12. Integration Clients
- External services
- Client implementations
- APIs consumed

### Generation Strategy
**Multi-pass:**
1. System Overview
2. Module/Service Summaries
3. Class Role Inventory
4. Key Flows (REST/messaging)
5. Config & Runtime Behavior

### Taxonomy
| Term | Definition |
|------|------------|
| Controller | Inbound HTTP/messaging handler |
| Service | Business logic |
| Repository | Data access |
| Entity | Persistent domain object |
| DTO | API contract |
| REST Client | Outbound HTTP |
| Messaging Client | Publish/consume messages |
| Configuration | Runtime behavior definition |

---

## 3. Documentation Rules

### Security
- Redact: API keys, passwords, connection strings, tokens
- Use: `[REDACTED]`, `${SECRET_NAME}`

### Accuracy
- Document only what exists
- State *"Information not available"* if unknown
- Never hallucinate

### Format
- Tables for structured data
- Code blocks for examples
- Mermaid diagrams where required
- Keep language clear and factual

### Maintenance
- Update documentation when architecture changes
- Keep version history at top of document
- Date all major updates

---

## Best Practices Summary

1. **Architecture Guide** — For humans, conceptual understanding
2. **Codebase Reference** — For AI agents, technical details
3. **Diagrams required** — C4 Context, Flowcharts, Sequence, ERD
4. **No secrets** — Always redact sensitive information
5. **Factual only** — No speculation, no future features
6. **Incremental generation** — Build in multiple passes
7. **Consistent structure** — Follow chapter templates exactly
8. **Update regularly** — Keep docs in sync with code
