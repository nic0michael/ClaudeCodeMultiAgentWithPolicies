# Build Practices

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

## 11. Dependency Verification

```bash
./gradlew --write-verification-metadata sha256
```

Generates `gradle/verification-metadata.xml` for security

---

## 12. Multi-Module Projects

**settings.gradle.kts:**
```kotlin
include("api", "domain", "infrastructure", "application")
```

**Module dependencies:**
```kotlin
dependencies {
    implementation(project(":domain"))
}
```

**Layer rules:**
- Domain: no external dependencies
- Application: depends on domain
- Infrastructure: implements domain interfaces
- API: depends on application

---

## 13. Common Tasks

```bash
./gradlew build          # Build project
./gradlew test           # Run tests
./gradlew bootRun        # Run application
./gradlew bootJar        # Generate JAR
./gradlew clean build    # Clean build
./gradlew dependencies   # Dependency tree
```

---

## 14. Best Practices Checklist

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
