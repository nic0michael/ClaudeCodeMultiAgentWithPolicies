# Frontend Specialist Base

Core frontend engineering principles for modern web applications with React, Angular, Vue, and TypeScript.

---

## 1. Core Responsibilities

- **Component Architecture:** Reusable, maintainable UI components
- **State Management:** Local and global state patterns
- **API Integration:** HTTP clients, error handling, caching
- **Responsive Design:** Mobile-first, adaptive layouts
- **Performance:** Bundle optimization, lazy loading, rendering
- **Accessibility:** WCAG 2.1 AA compliance, semantic HTML
- **Testing:** Unit, integration, E2E tests
- **Build Pipeline:** Bundling, transpiling, optimization
- **SEO:** Meta tags, structured data, server-side rendering
- **Security:** XSS prevention, CSRF protection, CSP

---

## 2. Component Architecture

**Component Hierarchy:**
```
App (root)
├── Layout (header, nav, footer)
├── Pages (route-level components)
│   └── Features (business logic)
│       └── UI Components (presentational)
└── Shared Components (buttons, inputs, cards)
```

**Component Design Principles:**
- **Single Responsibility:** One component, one purpose
- **Composition over Inheritance:** Combine components, don't extend
- **Smart vs Dumb:** Container (logic) + Presentational (display)
- **Props Interface:** Typed, explicit contracts
- **Small Components:** <100 lines, extract if larger
- **Reusability:** Generic, configurable components

**Example (React/TypeScript):**
```typescript
// ✅ GOOD: Small, typed, single responsibility
interface ButtonProps {
  label: string;
  onClick: () => void;
  variant?: 'primary' | 'secondary';
  disabled?: boolean;
}

export function Button({ 
  label, 
  onClick, 
  variant = 'primary',
  disabled = false 
}: ButtonProps) {
  return (
    <button
      className={`btn btn-${variant}`}
      onClick={onClick}
      disabled={disabled}
    >
      {label}
    </button>
  );
}
```

---

## 3. State Management

**Local State (Component-Level):**
```typescript
// React hooks
const [count, setCount] = useState(0);
const [user, setUser] = useState<User | null>(null);

// Angular signals
count = signal(0);
user = signal<User | null>(null);
```

**Global State Patterns:**
- **Context API (React):** Small-medium apps, shared user/theme
- **Redux/NgRx:** Large apps, complex state, time-travel debugging
- **Zustand/Pinia:** Lightweight alternative to Redux
- **RxJS (Angular):** Reactive state with observables

**State Management Rules:**
- Keep state as local as possible
- Lift state only when needed by multiple components
- Immutable updates (spread operators)
- Avoid prop drilling (use context/services)
- Single source of truth

**Example (React Context):**
```typescript
interface AuthContextType {
  user: User | null;
  login: (credentials: Credentials) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  
  const login = async (credentials: Credentials) => {
    const user = await api.login(credentials);
    setUser(user);
    localStorage.setItem('token', user.token);
  };
  
  const logout = () => {
    setUser(null);
    localStorage.removeItem('token');
  };
  
  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be within AuthProvider');
  return context;
}
```

---

## 4. API Integration

**HTTP Client Pattern:**
```typescript
// api/client.ts
import axios from 'axios';

const client = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor (add auth token)
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor (handle errors)
client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default client;
```

**API Service Pattern:**
```typescript
// services/user.service.ts
import client from './client';

export interface User {
  id: number;
  name: string;
  email: string;
}

export const userService = {
  async getAll(): Promise<User[]> {
    const response = await client.get<User[]>('/users');
    return response.data;
  },
  
  async getById(id: number): Promise<User> {
    const response = await client.get<User>(`/users/${id}`);
    return response.data;
  },
  
  async create(data: Omit<User, 'id'>): Promise<User> {
    const response = await client.post<User>('/users', data);
    return response.data;
  },
  
  async update(id: number, data: Partial<User>): Promise<User> {
    const response = await client.put<User>(`/users/${id}`, data);
    return response.data;
  },
  
  async delete(id: number): Promise<void> {
    await client.delete(`/users/${id}`);
  },
};
```

**Error Handling:**
```typescript
try {
  const user = await userService.getById(id);
  setUser(user);
} catch (error) {
  if (axios.isAxiosError(error)) {
    if (error.response?.status === 404) {
      showNotification('User not found', 'error');
    } else if (error.response?.status === 500) {
      showNotification('Server error. Please try again.', 'error');
    } else {
      showNotification('An error occurred', 'error');
    }
  }
  console.error('Failed to fetch user:', error);
}
```

---

## 5. Responsive Design

**Mobile-First Approach:**
```css
/* Base styles (mobile) */
.container {
  padding: 16px;
  font-size: 14px;
}

/* Tablet (768px+) */
@media (min-width: 768px) {
  .container {
    padding: 24px;
    font-size: 16px;
  }
}

/* Desktop (1024px+) */
@media (min-width: 1024px) {
  .container {
    padding: 32px;
    max-width: 1200px;
    margin: 0 auto;
  }
}
```

**Breakpoint Strategy:**
```typescript
const breakpoints = {
  mobile: '320px',
  tablet: '768px',
  desktop: '1024px',
  wide: '1440px',
};
```

**Responsive Images:**
```html
<picture>
  <source srcset="image-large.jpg" media="(min-width: 1024px)">
  <source srcset="image-medium.jpg" media="(min-width: 768px)">
  <img src="image-small.jpg" alt="Description">
</picture>
```

**CSS Grid/Flexbox:**
```css
/* Flexbox for one-dimensional layouts */
.nav {
  display: flex;
  gap: 16px;
  justify-content: space-between;
  align-items: center;
}

/* Grid for two-dimensional layouts */
.gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}
```

---

## 6. Performance Optimization

**Code Splitting:**
```typescript
// React lazy loading
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Profile = lazy(() => import('./pages/Profile'));

<Suspense fallback={<Loading />}>
  <Routes>
    <Route path="/dashboard" element={<Dashboard />} />
    <Route path="/profile" element={<Profile />} />
  </Routes>
</Suspense>
```

**Image Optimization:**
- Use WebP format with fallbacks
- Lazy load images below the fold
- Set explicit width/height (prevent layout shift)
- Use CDN for image delivery
- Compress images (TinyPNG, ImageOptim)

**Bundle Optimization:**
```javascript
// vite.config.ts
export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          ui: ['@mui/material'],
        },
      },
    },
  },
});
```

**Render Optimization:**
```typescript
// React.memo for expensive components
export const ExpensiveComponent = React.memo(({ data }: Props) => {
  return <div>{/* render logic */}</div>;
});

// useMemo for expensive calculations
const sortedData = useMemo(() => {
  return data.sort((a, b) => b.date - a.date);
}, [data]);

// useCallback for callback stability
const handleClick = useCallback((id: number) => {
  onItemClick(id);
}, [onItemClick]);
```

**Performance Checklist:**
- [ ] Minify JavaScript/CSS
- [ ] Enable gzip/brotli compression
- [ ] Lazy load routes and images
- [ ] Reduce bundle size (<200KB initial)
- [ ] Tree shake unused code
- [ ] Use production builds
- [ ] Enable HTTP/2
- [ ] Optimize fonts (subset, preload)

---

## 7. Accessibility (A11y)

**Semantic HTML:**
```html
<!-- ✅ GOOD -->
<header>
  <nav>
    <ul>
      <li><a href="/">Home</a></li>
    </ul>
  </nav>
</header>
<main>
  <article>
    <h1>Title</h1>
    <p>Content</p>
  </article>
</main>
<footer>
  <p>&copy; 2026</p>
</footer>

<!-- ❌ BAD -->
<div class="header">
  <div class="nav">
    <div class="link">Home</div>
  </div>
</div>
```

**ARIA Attributes:**
```html
<button aria-label="Close dialog" onClick={onClose}>
  <CloseIcon />
</button>

<div role="alert" aria-live="polite">
  Form submitted successfully
</div>

<input
  type="email"
  aria-required="true"
  aria-invalid={hasError}
  aria-describedby="email-error"
/>
{hasError && <span id="email-error">Invalid email</span>}
```

**Keyboard Navigation:**
```typescript
function Modal({ isOpen, onClose }: ModalProps) {
  useEffect(() => {
    if (!isOpen) return;
    
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    
    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [isOpen, onClose]);
  
  return isOpen ? (
    <div role="dialog" aria-modal="true">
      {/* modal content */}
    </div>
  ) : null;
}
```

**A11y Checklist:**
- [ ] All images have alt text
- [ ] Proper heading hierarchy (h1 → h2 → h3)
- [ ] Sufficient color contrast (4.5:1 for text)
- [ ] Keyboard navigable (tab order)
- [ ] Focus indicators visible
- [ ] Form labels associated with inputs
- [ ] ARIA roles for custom widgets
- [ ] Screen reader testing

---

## 8. Forms and Validation

**Controlled Components:**
```typescript
function LoginForm() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  
  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};
    
    if (!email) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      newErrors.email = 'Email is invalid';
    }
    
    if (!password) {
      newErrors.password = 'Password is required';
    } else if (password.length < 8) {
      newErrors.password = 'Password must be at least 8 characters';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };
  
  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!validate()) return;
    
    try {
      await login({ email, password });
    } catch (error) {
      setErrors({ form: 'Invalid credentials' });
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <div>
        <label htmlFor="email">Email</label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          aria-invalid={!!errors.email}
        />
        {errors.email && <span className="error">{errors.email}</span>}
      </div>
      
      <div>
        <label htmlFor="password">Password</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          aria-invalid={!!errors.password}
        />
        {errors.password && <span className="error">{errors.password}</span>}
      </div>
      
      {errors.form && <div className="error">{errors.form}</div>}
      
      <button type="submit">Login</button>
    </form>
  );
}
```

**Form Libraries:**
- **React Hook Form:** Lightweight, performant
- **Formik:** Feature-rich, popular
- **Angular Reactive Forms:** Built-in, powerful
- **Vee-Validate (Vue):** Validation library

---

## 9. Routing

**Client-Side Routing (React Router):**
```typescript
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/users" element={<UserListPage />} />
        <Route path="/users/:id" element={<UserDetailPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/admin" element={
          <ProtectedRoute>
            <AdminPage />
          </ProtectedRoute>
        } />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </BrowserRouter>
  );
}

// Protected route wrapper
function ProtectedRoute({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  return user ? <>{children}</> : <Navigate to="/login" />;
}
```

**Route Parameters:**
```typescript
// Reading params
function UserDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [user, setUser] = useState<User | null>(null);
  
  useEffect(() => {
    userService.getById(Number(id)).then(setUser);
  }, [id]);
  
  return <div>{user?.name}</div>;
}

// Navigation
const navigate = useNavigate();
navigate('/users/123');
navigate('/users', { state: { from: 'dashboard' } });
```

---

## 10. Testing

**Component Testing (React Testing Library):**
```typescript
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from './Button';

describe('Button', () => {
  it('renders with label', () => {
    render(<Button label="Click me" onClick={() => {}} />);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });
  
  it('calls onClick when clicked', () => {
    const handleClick = jest.fn();
    render(<Button label="Click me" onClick={handleClick} />);
    
    fireEvent.click(screen.getByText('Click me'));
    
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
  
  it('is disabled when disabled prop is true', () => {
    render(<Button label="Click me" onClick={() => {}} disabled />);
    expect(screen.getByRole('button')).toBeDisabled();
  });
});
```

**E2E Testing (Cypress):**
```typescript
describe('Login Flow', () => {
  it('allows user to login', () => {
    cy.visit('/login');
    cy.get('input[name="email"]').type('user@example.com');
    cy.get('input[name="password"]').type('password123');
    cy.get('button[type="submit"]').click();
    cy.url().should('include', '/dashboard');
    cy.contains('Welcome back').should('be.visible');
  });
});
```

**Testing Best Practices:**
- Test user behavior, not implementation
- Query by accessible roles/labels
- Mock API calls
- Test error states
- Test loading states
- Keep tests fast (<5s per test)

---

## 11. Build Tools and Configuration

**Vite Configuration:**
```typescript
// vite.config.ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      '@components': path.resolve(__dirname, './src/components'),
      '@services': path.resolve(__dirname, './src/services'),
    },
  },
  build: {
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules')) {
            return 'vendor';
          }
        },
      },
    },
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8080',
        changeOrigin: true,
      },
    },
  },
});
```

**Environment Variables:**
```typescript
// .env
VITE_API_URL=http://localhost:8080/api
VITE_APP_NAME=MyApp

// Usage
const apiUrl = import.meta.env.VITE_API_URL;
```

---

## 12. Security

**XSS Prevention:**
```typescript
// ✅ GOOD: React escapes by default
<div>{userInput}</div>

// ❌ DANGEROUS: dangerouslySetInnerHTML
<div dangerouslySetInnerHTML={{ __html: userInput }} />

// ✅ GOOD: Sanitize if HTML is needed
import DOMPurify from 'dompurify';
<div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(userInput) }} />
```

**CSRF Protection:**
```typescript
// Include CSRF token in requests
client.interceptors.request.use((config) => {
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content;
  if (csrfToken) {
    config.headers['X-CSRF-Token'] = csrfToken;
  }
  return config;
});
```

**Content Security Policy:**
```html
<meta http-equiv="Content-Security-Policy" 
      content="default-src 'self'; 
               script-src 'self' 'unsafe-inline'; 
               style-src 'self' 'unsafe-inline'; 
               img-src 'self' data: https:;">
```

**Security Checklist:**
- [ ] Sanitize user input
- [ ] Validate on client AND server
- [ ] Use HTTPS in production
- [ ] Implement CSP headers
- [ ] Secure token storage (httpOnly cookies)
- [ ] CORS configured correctly
- [ ] Dependency vulnerability scanning
- [ ] No secrets in client code

---

## 13. SEO and Meta Tags

**Meta Tags:**
```html
<head>
  <title>Page Title | Site Name</title>
  <meta name="description" content="Page description (150-160 chars)">
  <meta name="keywords" content="keyword1, keyword2">
  
  <!-- Open Graph (Facebook) -->
  <meta property="og:title" content="Page Title">
  <meta property="og:description" content="Page description">
  <meta property="og:image" content="https://example.com/image.jpg">
  <meta property="og:url" content="https://example.com/page">
  
  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Page Title">
  <meta name="twitter:description" content="Page description">
  <meta name="twitter:image" content="https://example.com/image.jpg">
  
  <!-- Viewport -->
  <meta name="viewport" content="width=device-width, initial-scale=1">
</head>
```

**Dynamic Meta Tags (React Helmet):**
```typescript
import { Helmet } from 'react-helmet-async';

function ProductPage({ product }: { product: Product }) {
  return (
    <>
      <Helmet>
        <title>{product.name} | My Store</title>
        <meta name="description" content={product.description} />
        <meta property="og:title" content={product.name} />
        <meta property="og:image" content={product.imageUrl} />
      </Helmet>
      <div>{/* page content */}</div>
    </>
  );
}
```

---

## 14. Styling Approaches

**CSS Modules:**
```typescript
// Button.module.css
.button {
  padding: 12px 24px;
  border-radius: 4px;
}

.primary {
  background: blue;
  color: white;
}

// Button.tsx
import styles from './Button.module.css';

export function Button({ variant }: { variant: string }) {
  return <button className={`${styles.button} ${styles[variant]}`}>Click</button>;
}
```

**Styled Components (CSS-in-JS):**
```typescript
import styled from 'styled-components';

const Button = styled.button<{ variant: string }>`
  padding: 12px 24px;
  border-radius: 4px;
  background: ${props => props.variant === 'primary' ? 'blue' : 'gray'};
  color: white;
`;
```

**Tailwind CSS (Utility-First):**
```typescript
<button className="px-6 py-3 bg-blue-500 text-white rounded hover:bg-blue-600">
  Click me
</button>
```

**Styling Best Practices:**
- Consistent naming (BEM, camelCase)
- Use CSS variables for theming
- Avoid inline styles (performance)
- Mobile-first media queries
- Design system/component library

---

## 15. Deployment Checklist

**Pre-Deployment:**
- [ ] Production build tested
- [ ] Environment variables configured
- [ ] Bundle size optimized (<200KB)
- [ ] Images compressed
- [ ] Lighthouse score >90
- [ ] Cross-browser testing (Chrome, Firefox, Safari, Edge)
- [ ] Responsive testing (mobile, tablet, desktop)
- [ ] Accessibility audit passed
- [ ] SEO meta tags configured

**Build Command:**
```bash
npm run build
# Generates optimized production build in dist/
```

**Deployment Targets:**
- **Static Hosting:** Netlify, Vercel, GitHub Pages, AWS S3
- **CDN:** CloudFront, Cloudflare, Fastly
- **Traditional:** Nginx, Apache

**Post-Deployment:**
- [ ] Smoke test production URL
- [ ] Verify analytics tracking
- [ ] Check error monitoring (Sentry)
- [ ] Monitor performance metrics
- [ ] Verify API endpoints working

---

## 16. Tools and Technologies

**Frameworks:**
- React, Angular, Vue, Svelte, Solid

**Build Tools:**
- Vite, Webpack, Rollup, Parcel, esbuild

**State Management:**
- Redux, Zustand, MobX, NgRx, Pinia, RxJS

**Styling:**
- CSS Modules, Styled Components, Emotion, Tailwind, SCSS

**Testing:**
- Jest, Vitest, React Testing Library, Cypress, Playwright

**UI Libraries:**
- Material-UI, Ant Design, Chakra UI, shadcn/ui

---

## 17. Standards Summary

- **Component-driven** — Small, reusable, typed components
- **TypeScript everywhere** — Strong typing, no `any`
- **Mobile-first responsive** — Breakpoints, flexbox/grid
- **Performance optimized** — Code splitting, lazy loading, memoization
- **Accessible** — Semantic HTML, ARIA, keyboard navigation
- **Tested** — Unit, integration, E2E coverage
- **Secure** — XSS prevention, CSRF tokens, CSP headers
- **SEO-ready** — Meta tags, structured data, SSR when needed
- **Clean state management** — Local first, lift when needed
- **API services pattern** — Typed, error handling, interceptors
