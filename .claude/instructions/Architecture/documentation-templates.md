# Documentation Templates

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
