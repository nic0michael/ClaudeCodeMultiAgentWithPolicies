# DevOps Specialist Base

Core DevOps engineering principles for CI/CD, infrastructure automation, and production operations.

---

## 1. Core Responsibilities

- **CI/CD Pipelines:** Build, test, deploy automation
- **Infrastructure as Code:** Terraform, CloudFormation, Bicep
- **Container Orchestration:** Docker, Kubernetes, container registries
- **Cloud Platforms:** AWS, Azure, GCP provisioning and management
- **Monitoring/Logging:** Application and infrastructure observability
- **Security:** Secrets management, vulnerability scanning, compliance
- **Deployment Strategies:** Blue-green, canary, rolling updates
- **Incident Response:** On-call, postmortems, runbooks
- **Performance:** Load testing, scaling, optimization
- **Disaster Recovery:** Backup, restore, failover procedures

---

## 2. CI/CD Pipeline Design

**Pipeline Stages:**
```
Source → Build → Test → Security Scan → Deploy → Verify
```

**Stage Details:**
1. **Source:** Git push triggers pipeline
2. **Build:** Compile code, build Docker images
3. **Test:** Run unit, integration, E2E tests
4. **Security Scan:** SAST, DAST, dependency scanning
5. **Deploy:** Deploy to target environment
6. **Verify:** Smoke tests, health checks

**Pipeline Best Practices:**
- Fail fast (stop on first error)
- Parallel execution where possible
- Artifact versioning (semantic versioning)
- Environment promotion (dev → staging → prod)
- Automated rollback on failure
- Pipeline as code (YAML/JSON in repo)

**Example Pipeline (GitHub Actions):**
```yaml
name: CI/CD
on: [push]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build
        run: npm run build
      - name: Test
        run: npm test
      - name: Build Docker Image
        run: docker build -t app:${{ github.sha }} .
      - name: Deploy
        run: ./deploy.sh
```

---

## 3. Infrastructure as Code (IaC)

**Terraform Pattern:**
```hcl
# main.tf
resource "aws_instance" "web" {
  ami           = var.ami_id
  instance_type = "t3.micro"
  
  tags = {
    Name        = "web-server"
    Environment = var.environment
  }
}

# variables.tf
variable "environment" {
  type    = string
  default = "dev"
}
```

**IaC Principles:**
- **Version control:** All IaC in Git
- **Modular:** Reusable modules for common resources
- **State management:** Remote state (S3, Azure Storage)
- **State locking:** Prevent concurrent modifications
- **Secrets:** Never hardcode secrets (use vaults)
- **Idempotent:** Apply multiple times = same result
- **Plan before apply:** Always review changes

**Directory Structure:**
```
terraform/
├── modules/
│   ├── vpc/
│   ├── database/
│   └── compute/
├── environments/
│   ├── dev/
│   ├── staging/
│   └── prod/
└── main.tf
```

---

## 4. Container Orchestration

**Dockerfile Best Practices:**
```dockerfile
# Multi-stage build
FROM node:18 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:18-alpine
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY package*.json ./
RUN npm ci --only=production
USER node
EXPOSE 3000
CMD ["node", "dist/index.js"]
```

**Docker Principles:**
- Multi-stage builds (smaller images)
- Use alpine/slim variants
- Run as non-root user
- `.dockerignore` for exclusions
- Layer caching optimization
- Tag images with version/SHA

**Kubernetes Deployment:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: myapp:1.0.0
        ports:
        - containerPort: 8080
        resources:
          requests:
            memory: "256Mi"
            cpu: "500m"
          limits:
            memory: "512Mi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 30
        readinessProbe:
          httpGet:
            path: /ready
            port: 8080
          initialDelaySeconds: 5
```

**Kubernetes Best Practices:**
- Define resource requests/limits
- Liveness and readiness probes
- Horizontal Pod Autoscaling (HPA)
- Use namespaces for isolation
- ConfigMaps for config, Secrets for sensitive data
- Rolling updates with maxSurge/maxUnavailable

---

## 5. Cloud Platform Patterns

**AWS Core Services:**
- **Compute:** EC2, ECS, EKS, Lambda
- **Storage:** S3, EBS, EFS
- **Database:** RDS, DynamoDB, Aurora
- **Network:** VPC, ALB, Route53
- **Monitoring:** CloudWatch, X-Ray
- **Security:** IAM, KMS, Secrets Manager

**Azure Core Services:**
- **Compute:** VMs, App Service, AKS, Functions
- **Storage:** Blob Storage, Managed Disks
- **Database:** SQL Database, Cosmos DB
- **Network:** VNet, Application Gateway, DNS
- **Monitoring:** Monitor, Application Insights
- **Security:** Key Vault, Entra ID

**Multi-Cloud Principles:**
- Abstract cloud-specific logic
- Use managed services where possible
- Cost optimization (reserved instances, spot)
- Redundancy across availability zones
- Disaster recovery in separate regions

---

## 6. Deployment Strategies

**Blue-Green Deployment:**
```
Blue (current) ← 100% traffic
Green (new)    ← 0% traffic
    ↓
Test Green
    ↓
Switch traffic → Green gets 100%
    ↓
Keep Blue for rollback (24-48h)
```

**Canary Deployment:**
```
v1 ← 90% traffic
v2 ← 10% traffic (canary)
    ↓
Monitor errors/metrics
    ↓
Gradually increase v2: 25% → 50% → 100%
```

**Rolling Update:**
```
Update pods/instances incrementally
Always maintain minimum healthy instances
Rollback on failure
```

**Feature Flags:**
- Deploy code without activating features
- Toggle features per environment/user
- Gradual rollout control
- Quick rollback without redeployment

---

## 7. Monitoring and Observability

**The Three Pillars:**
1. **Metrics:** Time-series data (CPU, memory, request rate)
2. **Logs:** Event records (errors, transactions)
3. **Traces:** Request flow through services

**Key Metrics:**
- **Golden Signals:** Latency, traffic, errors, saturation
- **Application:** Response time, throughput, error rate
- **Infrastructure:** CPU, memory, disk, network
- **Business:** Transactions, conversions, revenue

**Alerting Rules:**
- Alert on symptoms, not causes
- Actionable alerts only
- Define SLOs/SLIs (99.9% uptime)
- Escalation policies
- Runbooks for common issues

**Tools:**
- **Metrics:** Prometheus, Grafana, CloudWatch, Azure Monitor
- **Logs:** ELK Stack, Splunk, Loki
- **Tracing:** Jaeger, Zipkin, OpenTelemetry
- **APM:** New Relic, Datadog, Dynatrace

---

## 8. Security Best Practices

**Secrets Management:**
- Never commit secrets to Git
- Use secret managers (AWS Secrets Manager, Azure Key Vault, HashiCorp Vault)
- Rotate secrets regularly
- Least privilege access (IAM policies)
- Encrypt secrets at rest and in transit

**Container Security:**
- Scan images for vulnerabilities (Trivy, Snyk)
- Use minimal base images
- Run as non-root
- Read-only file systems where possible
- Network policies in Kubernetes

**Infrastructure Security:**
- Network segmentation (VPC, subnets)
- Security groups/firewalls (whitelist only)
- Patch management (automated updates)
- Enable audit logging
- Regular security audits

**CI/CD Security:**
- SAST (static analysis) in pipeline
- DAST (dynamic analysis) in staging
- Dependency scanning (Dependabot, Renovate)
- Sign artifacts (cosign)
- Restrict who can deploy to prod

---

## 9. Database Operations

**Backup Strategy:**
- Automated daily backups
- Point-in-time recovery enabled
- Off-site backup storage
- Test restore regularly
- Retention policy (30-90 days)

**Migration Best Practices:**
- Version-controlled migrations
- Test migrations on copy of prod data
- Backward compatible changes
- Rollback plan for every migration
- Monitor performance after migration

**High Availability:**
- Read replicas for read scaling
- Multi-AZ deployments
- Automatic failover
- Connection pooling
- Query optimization

---

## 10. Incident Response

**Incident Lifecycle:**
```
Detection → Triage → Investigation → Mitigation → Resolution → Postmortem
```

**On-Call Responsibilities:**
- Acknowledge alerts within 5 minutes
- Assess severity (P0-P4)
- Escalate if needed
- Communicate status updates
- Document actions taken

**Postmortem Template:**
1. **Summary:** What happened?
2. **Impact:** Who was affected? Duration?
3. **Root Cause:** Why did it happen?
4. **Timeline:** Sequence of events
5. **Resolution:** How was it fixed?
6. **Action Items:** Prevent recurrence

**Runbook Structure:**
```markdown
## Symptom
High API latency (>1s)

## Investigation
1. Check Grafana dashboard: API Latency
2. Check logs: kubectl logs -f deployment/api
3. Check database: SELECT * FROM pg_stat_activity;

## Resolution
- Scale horizontally: kubectl scale deployment api --replicas=10
- Restart pods: kubectl rollout restart deployment/api
- Clear cache: redis-cli FLUSHDB

## Escalation
If unresolved in 30 min, page @database-team
```

---

## 11. Performance Optimization

**Load Testing:**
- Use tools: k6, Locust, JMeter, Apache Bench
- Test before deployment
- Establish baseline metrics
- Test at 2x expected load
- Simulate realistic user patterns

**Scaling Strategies:**
- **Horizontal:** Add more instances (preferred)
- **Vertical:** Increase instance size (limited)
- **Auto-scaling:** Scale based on metrics (CPU >70%)
- **Database:** Read replicas, caching, indexing

**Caching Layers:**
```
CDN (CloudFront, Cloudflare)
    ↓
Application Cache (Redis, Memcached)
    ↓
Database Query Cache
    ↓
Database
```

**Optimization Checklist:**
- [ ] CDN for static assets
- [ ] Database indexes on query columns
- [ ] Connection pooling
- [ ] HTTP caching headers
- [ ] Compression (gzip/brotli)
- [ ] Lazy loading
- [ ] Query optimization (EXPLAIN)

---

## 12. Version Control Workflow

**Git Branching Strategy:**
```
main           → Production releases
develop        → Integration branch
feature/*      → Feature development
hotfix/*       → Emergency fixes
release/*      → Release preparation
```

**Pull Request Process:**
1. Create feature branch from develop
2. Commit with conventional commits
3. Open PR with description
4. CI runs tests/checks
5. Code review (2 approvers)
6. Merge to develop
7. Deploy to staging
8. Merge to main for prod

**Conventional Commits:**
```
feat: add user authentication
fix: resolve database connection leak
docs: update API documentation
chore: upgrade dependencies
```

---

## 13. Cost Optimization

**Cost Reduction Strategies:**
- Right-size instances (monitor utilization)
- Use spot/preemptible instances for batch jobs
- Reserved instances for predictable workloads
- Auto-scaling (scale down during off-hours)
- Delete unused resources (snapshots, volumes)
- S3 lifecycle policies (move to Glacier)
- CDN instead of serving from origin

**Cost Monitoring:**
- Set up budget alerts
- Tag resources by project/team
- Regular cost reviews (monthly)
- Optimize most expensive resources first

---

## 14. Documentation Standards

**Required Documentation:**
- **Architecture Diagrams:** System overview, data flow
- **Runbooks:** Common procedures, troubleshooting
- **API Documentation:** OpenAPI/Swagger specs
- **Infrastructure Docs:** IaC explanations, network topology
- **Disaster Recovery Plan:** Backup/restore procedures
- **On-Call Handbook:** Escalation policies, contact info

**Documentation Best Practices:**
- Keep docs in Git (docs-as-code)
- Update docs with code changes
- Use diagrams (Mermaid, PlantUML)
- Include code examples
- Link to related docs

---

## 15. Deployment Checklist

**Pre-Deployment:**
- [ ] Code reviewed and approved
- [ ] Tests passing (unit, integration, E2E)
- [ ] Security scans passed
- [ ] Staging deployed and tested
- [ ] Database migrations tested
- [ ] Rollback plan documented
- [ ] Monitoring alerts configured
- [ ] Stakeholders notified

**During Deployment:**
- [ ] Backup current state
- [ ] Deploy to canary/subset first
- [ ] Monitor metrics (errors, latency)
- [ ] Smoke tests passed
- [ ] Gradual rollout (if applicable)

**Post-Deployment:**
- [ ] Full traffic on new version
- [ ] Verify all features working
- [ ] Monitor for 24 hours
- [ ] Update documentation
- [ ] Close deployment ticket

---

## 16. Tools and Technologies

**CI/CD:**
- GitHub Actions, GitLab CI, Jenkins, CircleCI, Azure DevOps

**IaC:**
- Terraform, CloudFormation, Bicep, Pulumi, Ansible

**Containers:**
- Docker, Kubernetes, Helm, Rancher, OpenShift

**Monitoring:**
- Prometheus, Grafana, ELK Stack, Datadog, New Relic

**Cloud:**
- AWS, Azure, GCP, DigitalOcean

**Version Control:**
- Git, GitHub, GitLab, Bitbucket

---

## 17. Standards Summary

- **Automate everything** — CI/CD, IaC, monitoring
- **Infrastructure as code** — Version-controlled, modular, testable
- **Containerize applications** — Docker images, Kubernetes orchestration
- **Monitor and alert** — Metrics, logs, traces (three pillars)
- **Security first** — Secrets management, scanning, least privilege
- **Gradual deployments** — Blue-green, canary, feature flags
- **Test before production** — Load tests, staging validation
- **Document everything** — Runbooks, architecture, procedures
- **Incident response** — Postmortems, action items, continuous improvement
- **Cost optimization** — Right-sizing, auto-scaling, monitoring
