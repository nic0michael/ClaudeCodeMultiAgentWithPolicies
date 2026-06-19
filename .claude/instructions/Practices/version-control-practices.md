# Version Control Practices

Git workflow with feature branch strategy and merge policies.

---

## 1. Branch Naming

**Format:** `feature/<feature_name>-<task_name>-<description>`

```bash
git checkout -b feature/auth-login-add-oauth-support
git checkout -b feature/orders-checkout-implement-payment-processing
git checkout -b feature/dashboard-analytics-add-charts

# Bug fixes
git checkout -b bugfix/<issue-number>-<description>

# Hot fixes
git checkout -b hotfix/<issue-number>-<description>

# Experiments
git checkout -b spike/<description>
```

---

## 2. Commit Messages

**Format:** `<type>(<scope>): <subject>`

**Types:**
- `feat` — New feature
- `fix` — Bug fix
- `docs` — Documentation only
- `style` — Code style (formatting, no logic change)
- `refactor` — Code change (no bug fix, no feature)
- `perf` — Performance improvement
- `test` — Adding/updating tests
- `chore` — Build process, tooling, dependencies

**Examples:**
```bash
git commit -m "feat(auth): add OAuth2 login support"
git commit -m "fix(orders): correct tax calculation for international orders"
git commit -m "refactor(dashboard): extract chart components"
git commit -m "test(checkout): add integration tests for payment flow"
```

**Detailed:**
```
feat(orders): implement payment processing

- Integrate with Stripe API
- Add payment validation
- Handle failed payment scenarios
- Add retry logic for transient failures

Closes #123
```

---

## 3. Merge Policy

**CRITICAL:** Always ask user before merging:
```
"Ready to merge feature/<branch-name> into <current-branch>?"
```

**Merge Process:**
```bash
# 1. Update feature branch
git checkout feature/auth-login-add-oauth-support
git fetch origin
git rebase origin/main

# 2. Run tests
npm test  # or pytest, mvn test, flutter test

# 3. Push
git push origin feature/auth-login-add-oauth-support

# 4. Create Pull Request or ask user

# 5. After approval, merge
git checkout main
git merge --no-ff feature/auth-login-add-oauth-support
git push origin main

# 6. Delete branch
git branch -d feature/auth-login-add-oauth-support
git push origin --delete feature/auth-login-add-oauth-support
```

**Merge Options:**
```bash
git merge --no-ff feature/branch-name         # Preserves history (default)
git merge --squash feature/branch-name        # Cleaner history, loses commits
git rebase main                                # Linear history, rewrites commits
```

---

## 4. Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] New feature
- [ ] Bug fix
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing completed

## Checklist
- [ ] Code follows project standards
- [ ] Self-review completed
- [ ] Tests pass locally
- [ ] Documentation updated
- [ ] No merge conflicts
```

---

## 5. Workflow Rules

**Do's:**
- ✅ Feature branch for every task
- ✅ Commit frequently with clear messages
- ✅ Pull/rebase from target branch regularly
- ✅ Run tests before pushing
- ✅ Keep branches short-lived (1-3 days)
- ✅ Delete branches after merge
- ✅ Self-review PR before requesting review

**Don'ts:**
- ❌ Commit directly to main/master
- ❌ Force push to shared branches
- ❌ Commit secrets or credentials
- ❌ Commit large binary files
- ❌ Leave branches unmerged for weeks
- ❌ Merge without tests passing
- ❌ Merge without code review (unless solo)

---

## 6. .gitignore Essentials

```gitignore
# Environment
.env
.env.local
.env.*.local

# Dependencies
node_modules/
venv/
.venv/
target/
build/

# IDE
.idea/
.vscode/
*.swp

# OS
.DS_Store
Thumbs.db

# Build
dist/
*.log
*.pyc
__pycache__/

# Secrets
*.key
*.pem
secrets/
credentials.json
```

---

## 7. Git Aliases

```bash
# Add to ~/.gitconfig
[alias]
    co = checkout
    br = branch
    ci = commit
    st = status
    unstage = reset HEAD --
    last = log -1 HEAD
    visual = log --oneline --graph --decorate --all
    feat = "!f() { git checkout -b feature/$1; }; f"
```

---

## 8. Branch Protection (Teams)

- ✅ Require PR reviews before merging
- ✅ Require status checks to pass
- ✅ Require branches up to date
- ✅ Require conversation resolution
- ✅ Disable force push to main
- ✅ Disable main branch deletion

---

## 9. Common Commands

```bash
git status
git diff
git add .
git commit -m "feat(scope): message"
git push origin feature/branch-name
git pull --rebase origin main
git log --oneline --graph --decorate

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- <file>

# Update from remote
git fetch origin
git rebase origin/main

# Clean merged branches
git branch --merged | grep -v "\\*\\|main\\|develop" | xargs -n 1 git branch -d
```

---

## 10. Workflow Summary

1. **Create feature branch:** `git checkout -b feature/<feature>-<task>-<description>`
2. **Commit:** `git commit -m "feat(scope): description"`
3. **Update:** `git fetch origin; git rebase origin/main`
4. **Push:** `git push origin feature/branch-name`
5. **Ask user:** "Ready to merge feature/branch-name into main?"
6. **Merge:** `git checkout main; git merge --no-ff feature/branch-name; git push`
7. **Clean up:** `git branch -d feature/branch-name; git push origin --delete feature/branch-name`

**Key Rules:**
- Feature branch naming: `feature/<feature>-<task>-<description>`
- Always ask user before merging
- Commit messages follow conventional format
- Keep branches short-lived (1-3 days)
- Tests pass before merge
- No secrets in version control
