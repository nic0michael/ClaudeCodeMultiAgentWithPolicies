# React Standards

React 18+ with TypeScript, hooks, modern patterns.

---

## 1. Component Structure

```typescript
// ✅ GOOD: Named function component with TypeScript
interface UserCardProps {
  user: User;
  onEdit: (userId: number) => void;
}

export function UserCard({ user, onEdit }: UserCardProps) {
  return (
    <div className="user-card">
      <h3>{user.name}</h3>
      <p>{user.email}</p>
      <button onClick={() => onEdit(user.id)}>Edit</button>
    </div>
  );
}

// ❌ BAD: Arrow function exported as default
export default ({ user, onEdit }) => {
  return <div>...</div>;
};

// ❌ BAD: No TypeScript props
export function UserCard(props) {
  return <div>...</div>;
}
```

**File Organization:**
```
src/
├── components/
│   ├── UserCard/
│   │   ├── UserCard.tsx
│   │   ├── UserCard.test.tsx
│   │   ├── UserCard.module.css
│   │   └── index.ts
│   └── Button/
│       ├── Button.tsx
│       ├── Button.test.tsx
│       └── index.ts
├── hooks/
│   ├── useUser.ts
│   └── useAuth.ts
├── pages/
│   ├── HomePage.tsx
│   └── UserProfilePage.tsx
├── services/
│   └── api.ts
└── types/
    └── user.ts
```

---

## 2. Props and Types

```typescript
// ✅ GOOD: Explicit props interface
interface ButtonProps {
  children: React.ReactNode;
  onClick: () => void;
  variant?: 'primary' | 'secondary';
  disabled?: boolean;
}

export function Button({ 
  children, 
  onClick, 
  variant = 'primary',
  disabled = false 
}: ButtonProps) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`btn btn-${variant}`}
    >
      {children}
    </button>
  );
}

// ❌ BAD: Any or no types
export function Button(props: any) {
  return <button>{props.children}</button>;
}
```

**Children Prop:**
```typescript
// ✅ GOOD: React.ReactNode for children
interface ContainerProps {
  children: React.ReactNode;
  className?: string;
}

export function Container({ children, className }: ContainerProps) {
  return <div className={className}>{children}</div>;
}
```

---

## 3. Hooks

**useState:**
```typescript
// ✅ GOOD: Type-safe useState
export function UserForm() {
  const [email, setEmail] = useState<string>('');
  const [age, setAge] = useState<number>(0);
  const [user, setUser] = useState<User | null>(null);
  
  return (
    <form>
      <input
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
      />
    </form>
  );
}

// ❌ BAD: State updated directly (mutation)
const [user, setUser] = useState({ name: 'Alice', age: 30 });
user.age = 31;  // Mutates state directly
```

**useEffect:**
```typescript
// ✅ GOOD: useEffect with dependencies
export function UserProfile({ userId }: { userId: number }) {
  const [user, setUser] = useState<User | null>(null);
  
  useEffect(() => {
    let cancelled = false;
    
    async function fetchUser() {
      const data = await api.getUser(userId);
      if (!cancelled) {
        setUser(data);
      }
    }
    
    fetchUser();
    
    return () => {
      cancelled = true;  // Cleanup
    };
  }, [userId]);  // Dependency array
  
  if (!user) return <div>Loading...</div>;
  
  return <div>{user.name}</div>;
}

// ❌ BAD: Missing dependencies
useEffect(() => {
  fetchUser(userId);  // userId not in dependency array
}, []);

// ❌ BAD: No cleanup for async
useEffect(() => {
  async function fetchUser() {
    const data = await api.getUser(userId);
    setUser(data);  // May set state after unmount
  }
  fetchUser();
}, [userId]);
```

**Custom Hooks:**
```typescript
// ✅ GOOD: Custom hook for data fetching
export function useUser(userId: number) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);
  
  useEffect(() => {
    let cancelled = false;
    
    async function fetchUser() {
      try {
        setLoading(true);
        const data = await api.getUser(userId);
        if (!cancelled) {
          setUser(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err as Error);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }
    
    fetchUser();
    
    return () => {
      cancelled = true;
    };
  }, [userId]);
  
  return { user, loading, error };
}

// Usage
export function UserProfile({ userId }: { userId: number }) {
  const { user, loading, error } = useUser(userId);
  
  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error.message}</div>;
  if (!user) return <div>User not found</div>;
  
  return <div>{user.name}</div>;
}
```

**useMemo and useCallback:**
```typescript
// ✅ GOOD: useMemo for expensive calculations
export function UserList({ users }: { users: User[] }) {
  const sortedUsers = useMemo(() => {
    return [...users].sort((a, b) => a.name.localeCompare(b.name));
  }, [users]);
  
  return (
    <ul>
      {sortedUsers.map(user => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
}

// ✅ GOOD: useCallback for callback functions
export function UserList({ users, onEdit }: { 
  users: User[];
  onEdit: (userId: number) => void;
}) {
  const handleEdit = useCallback((userId: number) => {
    onEdit(userId);
  }, [onEdit]);
  
  return (
    <ul>
      {users.map(user => (
        <UserCard key={user.id} user={user} onEdit={handleEdit} />
      ))}
    </ul>
  );
}

// ❌ BAD: Overuse of useMemo
const name = useMemo(() => user.name, [user.name]);  // Unnecessary
```

---

## 4. State Management

```typescript
// ✅ GOOD: Context for global state
interface AuthContextType {
  user: User | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  
  const login = async (email: string, password: string) => {
    const user = await api.login(email, password);
    setUser(user);
  };
  
  const logout = () => {
    setUser(null);
  };
  
  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
}

// Usage
export function LoginButton() {
  const { login } = useAuth();
  
  return <button onClick={() => login('email', 'pass')}>Login</button>;
}
```

---

## 5. Event Handling

```typescript
// ✅ GOOD: Type-safe event handlers
export function LoginForm() {
  const [email, setEmail] = useState('');
  
  const handleEmailChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setEmail(e.target.value);
  };
  
  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    console.log('Submit', email);
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <input type="email" value={email} onChange={handleEmailChange} />
      <button type="submit">Login</button>
    </form>
  );
}

// ❌ BAD: Any type for events
const handleChange = (e: any) => {
  setEmail(e.target.value);
};
```

---

## 6. Conditional Rendering

```typescript
// ✅ GOOD: Short-circuit for optional rendering
export function UserProfile({ user }: { user: User | null }) {
  return (
    <div>
      {user && <h1>{user.name}</h1>}
      {user?.email && <p>{user.email}</p>}
    </div>
  );
}

// ✅ GOOD: Ternary for either/or
export function UserStatus({ isActive }: { isActive: boolean }) {
  return (
    <div>
      {isActive ? (
        <span className="active">Active</span>
      ) : (
        <span className="inactive">Inactive</span>
      )}
    </div>
  );
}

// ❌ BAD: if/else with return
export function UserStatus({ isActive }: { isActive: boolean }) {
  if (isActive) {
    return <span className="active">Active</span>;
  } else {
    return <span className="inactive">Inactive</span>;
  }
}
```

---

## 7. Lists and Keys

```typescript
// ✅ GOOD: Use stable key (ID)
export function UserList({ users }: { users: User[] }) {
  return (
    <ul>
      {users.map(user => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
}

// ❌ BAD: Index as key (unstable)
{users.map((user, index) => (
  <li key={index}>{user.name}</li>
))}
```

---

## 8. Forms

```typescript
// ✅ GOOD: Controlled form with validation
export function UserForm() {
  const [email, setEmail] = useState('');
  const [age, setAge] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  
  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};
    
    if (!email) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      newErrors.email = 'Email is invalid';
    }
    
    if (!age) {
      newErrors.age = 'Age is required';
    } else if (parseInt(age) < 18) {
      newErrors.age = 'Must be 18 or older';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (validate()) {
      console.log('Submit', { email, age });
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <div>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        {errors.email && <span className="error">{errors.email}</span>}
      </div>
      
      <div>
        <input
          type="number"
          value={age}
          onChange={(e) => setAge(e.target.value)}
        />
        {errors.age && <span className="error">{errors.age}</span>}
      </div>
      
      <button type="submit">Submit</button>
    </form>
  );
}
```

---

## 9. Error Boundaries

```typescript
// ✅ GOOD: Error boundary class component
interface ErrorBoundaryProps {
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends React.Component<
  ErrorBoundaryProps,
  ErrorBoundaryState
> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false, error: null };
  }
  
  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error };
  }
  
  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
  }
  
  render() {
    if (this.state.hasError) {
      return this.props.fallback || <div>Something went wrong</div>;
    }
    
    return this.props.children;
  }
}

// Usage
<ErrorBoundary>
  <UserProfile userId={123} />
</ErrorBoundary>
```

---

## 10. Testing

```typescript
// ✅ GOOD: Component test with React Testing Library
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from './Button';

describe('Button', () => {
  it('should render children', () => {
    render(<Button onClick={() => {}}>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });
  
  it('should call onClick when clicked', () => {
    const handleClick = jest.fn();
    render(<Button onClick={handleClick}>Click me</Button>);
    
    fireEvent.click(screen.getByText('Click me'));
    
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
  
  it('should be disabled when disabled prop is true', () => {
    render(<Button onClick={() => {}} disabled>Click me</Button>);
    
    expect(screen.getByRole('button')).toBeDisabled();
  });
});
```

---

## 11. Performance

```typescript
// ✅ GOOD: React.memo for expensive components
export const UserCard = React.memo(({ user }: { user: User }) => {
  return (
    <div>
      <h3>{user.name}</h3>
      <p>{user.email}</p>
    </div>
  );
});

// ✅ GOOD: Split expensive components
export function Dashboard() {
  const [count, setCount] = useState(0);
  
  return (
    <div>
      <button onClick={() => setCount(count + 1)}>Count: {count}</button>
      <ExpensiveComponent />  {/* Won't re-render when count changes */}
    </div>
  );
}

const ExpensiveComponent = React.memo(() => {
  // Expensive calculations
  return <div>...</div>;
});
```

---

## 12. Styling

```typescript
// UserCard.module.css
.card {
  padding: 16px;
  border: 1px solid #ccc;
}

.title {
  font-size: 18px;
  font-weight: bold;
}

// UserCard.tsx
import styles from './UserCard.module.css';

export function UserCard({ user }: { user: User }) {
  return (
    <div className={styles.card}>
      <h3 className={styles.title}>{user.name}</h3>
    </div>
  );
}
```

---

## 13. Standards Checklist

- [ ] Functional components with TypeScript, named exports
- [ ] Explicit props interfaces, no `any`
- [ ] useState with types: `useState<Type>(initialValue)`
- [ ] useEffect cleanup: return cleanup function
- [ ] Custom hooks for reusable logic, start with `use`
- [ ] Context API for global state, create custom hook
- [ ] Type-safe event handlers: React.ChangeEvent, React.FormEvent
- [ ] Stable keys for lists: use ID, not index
- [ ] Controlled components: value + onChange
- [ ] React.memo for expensive components
