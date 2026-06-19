# C# Standards

C# coding standards for .NET applications.

---

## 1. Naming Conventions

```csharp
// ✅ GOOD: PascalCase for classes, methods, properties
public class UserService
{
    private readonly IUserRepository _userRepository;  // Private fields: _camelCase
    private readonly ILogger<UserService> _logger;
    
    public async Task<User> CreateUserAsync(UserRequest request) { }
}

// ✅ GOOD: Constants and enums - PascalCase
public const int MaxRetries = 3;
public enum OrderStatus { Pending, Paid, Shipped, Delivered, Cancelled }

// ❌ BAD
public class userService { }  // Wrong case
private readonly IUserRepository userRepository;  // Missing underscore
public const int MAX_RETRIES = 3;  // Wrong case
```

---

## 2. Properties

```csharp
// ✅ GOOD: Auto-properties
public class User
{
    public int Id { get; set; }
    public string Email { get; set; } = string.Empty;
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}

// ✅ GOOD: Init-only (immutable after construction)
public class User
{
    public int Id { get; init; }
    public string Email { get; init; } = string.Empty;
}

// ✅ GOOD: Validation in setter
public class Product
{
    private decimal _price;
    public decimal Price
    {
        get => _price;
        set
        {
            if (value < 0) throw new ArgumentException("Price cannot be negative", nameof(value));
            _price = value;
        }
    }
}

// ❌ BAD: Manual backing field when not needed
private string _email;
public string Email { get { return _email; } set { _email = value; } }
```

---

## 3. Nullability

```csharp
// ✅ GOOD: Enable in .csproj
<Nullable>enable</Nullable>

// ✅ GOOD: Use ? for nullable
public class User
{
    public string Email { get; set; } = string.Empty;  // Non-nullable
    public string? MiddleName { get; set; }  // Nullable
}

// ✅ GOOD: Null checks
public string GetFullName(User user)
{
    if (user is null) throw new ArgumentNullException(nameof(user));
    var fullName = user.FirstName;
    if (user.MiddleName is not null) fullName += $" {user.MiddleName}";
    fullName += $" {user.LastName}";
    return fullName;
}
```

---

## 4. Methods

```csharp
// ✅ GOOD: Focused method (< 20 lines)
public async Task<Order> CreateOrderAsync(OrderRequest request)
{
    ValidateOrderRequest(request);
    var order = new Order { UserId = request.UserId, Total = request.Total };
    await _orderRepository.SaveAsync(order);
    await _emailService.SendOrderConfirmationAsync(order);
    return order;
}

private void ValidateOrderRequest(OrderRequest request)
{
    if (request.UserId <= 0) throw new ArgumentException("User ID must be positive");
    if (request.Total <= 0) throw new ArgumentException("Order total must be positive");
}

// ✅ GOOD: Async all the way
public async Task<User> GetUserAsync(int userId)
{
    var user = await _userRepository.FindByIdAsync(userId);
    return user ?? throw new UserNotFoundException(userId);
}

// ✅ GOOD: ConfigureAwait(false) in libraries
var user = await _userRepository.FindByIdAsync(userId).ConfigureAwait(false);

// ❌ BAD: Blocking async
return _userRepository.FindByIdAsync(userId).Result;  // Deadlock risk

// ❌ BAD: async void (except event handlers)
public async void ProcessOrder(Order order) { }  // Can't catch exceptions
```

---

## 5. LINQ

```csharp
// ✅ GOOD: LINQ query
var activeUsers = users
    .Where(u => u.IsActive)
    .OrderBy(u => u.Email)
    .Take(10)
    .ToList();

var userEmails = users.Select(u => u.Email).ToList();
var userCount = users.Count(u => u.IsActive);

// ✅ GOOD: Method chaining
var result = orders
    .Where(o => o.Status == OrderStatus.Paid)
    .GroupBy(o => o.UserId)
    .Select(g => new { UserId = g.Key, TotalOrders = g.Count(), TotalAmount = g.Sum(o => o.Total) })
    .ToList();

// ❌ BAD: Manual loop when LINQ is simpler
var activeUsers = new List<User>();
foreach (var user in users) { if (user.IsActive) activeUsers.Add(user); }
```

---

## 6. Exception Handling

```csharp
// ✅ GOOD: Custom exception hierarchy
public class ServiceException : Exception
{
    public ServiceException(string message) : base(message) { }
    public ServiceException(string message, Exception innerException) : base(message, innerException) { }
}

public class UserNotFoundException : ServiceException
{
    public int UserId { get; }
    public UserNotFoundException(int userId) : base($"User not found: {userId}") { UserId = userId; }
}

// ✅ GOOD: Catch specific exceptions
try
{
    await _userRepository.SaveAsync(user);
}
catch (DbUpdateException ex)
{
    _logger.LogError(ex, "Failed to save user {UserId}", user.Id);
    throw new ServiceException("Failed to save user", ex);
}

// ❌ BAD: Catch generic Exception or empty catch
catch (Exception ex) { }  // Catches everything including programming errors
catch { }  // Swallows exception
```

---

## 7. Dependency Injection

```csharp
// ✅ GOOD: Constructor injection
public class UserService
{
    private readonly IUserRepository _userRepository;
    private readonly IEmailService _emailService;
    private readonly ILogger<UserService> _logger;
    
    public UserService(IUserRepository userRepository, IEmailService emailService, ILogger<UserService> logger)
    {
        _userRepository = userRepository ?? throw new ArgumentNullException(nameof(userRepository));
        _emailService = emailService ?? throw new ArgumentNullException(nameof(emailService));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }
}

// Register in Program.cs
builder.Services.AddScoped<IUserRepository, UserRepository>();
builder.Services.AddScoped<IEmailService, EmailService>();
builder.Services.AddScoped<UserService>();

// ❌ BAD: Service locator
var repository = ServiceLocator.Get<IUserRepository>();  // Anti-pattern
```

---

## 8. Entity Framework Core

```csharp
// ✅ GOOD: Entity with navigation properties
public class User
{
    public int Id { get; set; }
    public string Email { get; set; } = string.Empty;
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public ICollection<Order> Orders { get; set; } = new List<Order>();
}

public class Order
{
    public int Id { get; set; }
    public int UserId { get; set; }
    public decimal Total { get; set; }
    public User User { get; set; } = null!;
    public ICollection<OrderItem> Items { get; set; } = new List<OrderItem>();
}

// ✅ GOOD: DbContext configuration
public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }
    
    public DbSet<User> Users => Set<User>();
    public DbSet<Order> Orders => Set<Order>();
    
    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<User>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Email).IsRequired().HasMaxLength(255);
            entity.HasIndex(e => e.Email).IsUnique();
        });
        
        modelBuilder.Entity<Order>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Total).HasColumnType("decimal(10,2)");
            entity.HasOne(e => e.User).WithMany(u => u.Orders).HasForeignKey(e => e.UserId).OnDelete(DeleteBehavior.Cascade);
        });
    }
}

// ✅ GOOD: Include related entities
var users = await _context.Users.Include(u => u.Orders).ThenInclude(o => o.Items).ToListAsync();

// ✅ GOOD: AsNoTracking for read-only
var users = await _context.Users.AsNoTracking().Where(u => u.IsActive).ToListAsync();

// ❌ BAD: N+1 query problem
var users = await _context.Users.ToListAsync();
foreach (var user in users)
{
    var orders = await _context.Orders.Where(o => o.UserId == user.Id).ToListAsync();  // Separate query per user
}
```

---

## 9. ASP.NET Core Controllers

```csharp
// ✅ GOOD: Controller with DI
[ApiController]
[Route("api/[controller]")]
public class UsersController : ControllerBase
{
    private readonly UserService _userService;
    private readonly ILogger<UsersController> _logger;
    
    public UsersController(UserService userService, ILogger<UsersController> logger)
    {
        _userService = userService;
        _logger = logger;
    }
    
    [HttpGet("{id}")]
    [ProducesResponseType(typeof(UserResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<UserResponse>> GetUser(int id)
    {
        try
        {
            var user = await _userService.GetUserAsync(id);
            return Ok(new UserResponse(user));
        }
        catch (UserNotFoundException) { return NotFound(); }
    }
    
    [HttpPost]
    [ProducesResponseType(typeof(UserResponse), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<UserResponse>> CreateUser(CreateUserRequest request)
    {
        if (!ModelState.IsValid) return BadRequest(ModelState);
        var user = await _userService.CreateUserAsync(request);
        return CreatedAtAction(nameof(GetUser), new { id = user.Id }, new UserResponse(user));
    }
}
```

---

## 10. Records

```csharp
// ✅ GOOD: Record for immutable data
public record UserResponse(int Id, string Email, string FullName);
public record CreateUserRequest(string Email, string FirstName, string LastName);

// ✅ GOOD: Record with validation
public record CreateOrderRequest(int UserId, decimal Total)
{
    public CreateOrderRequest(int UserId, decimal Total) : this(UserId, Total)
    {
        if (UserId <= 0) throw new ArgumentException("User ID must be positive");
        if (Total <= 0) throw new ArgumentException("Total must be positive");
    }
}
```

---

## 11. Pattern Matching

```csharp
// ✅ GOOD: Switch expression
public string GetStatusMessage(OrderStatus status) => status switch
{
    OrderStatus.Pending => "Order is pending",
    OrderStatus.Paid => "Order has been paid",
    OrderStatus.Shipped => "Order has been shipped",
    OrderStatus.Delivered => "Order has been delivered",
    OrderStatus.Cancelled => "Order was cancelled",
    _ => throw new ArgumentException($"Unknown status: {status}")
};

// ✅ GOOD: Property pattern
public decimal CalculateDiscount(User user) => user switch
{
    { IsPremium: true, OrderCount: > 100 } => 0.20m,
    { IsPremium: true } => 0.15m,
    { OrderCount: > 50 } => 0.10m,
    _ => 0.05m
};

// ✅ GOOD: Type pattern
public string Describe(object obj) => obj switch
{
    string s => $"String: {s}",
    int i => $"Integer: {i}",
    User { Email: var email } => $"User: {email}",
    null => "null",
    _ => "Unknown"
};
```

---

## 12. Logging

```csharp
// ✅ GOOD: Structured logging with ILogger
public class UserService
{
    private readonly ILogger<UserService> _logger;
    
    public async Task<User> GetUserAsync(int userId)
    {
        _logger.LogInformation("Fetching user {UserId}", userId);
        var user = await _userRepository.FindByIdAsync(userId);
        if (user is null)
        {
            _logger.LogWarning("User not found {UserId}", userId);
            throw new UserNotFoundException(userId);
        }
        return user;
    }
    
    public async Task<User> CreateUserAsync(CreateUserRequest request)
    {
        try
        {
            var user = await _userRepository.SaveAsync(new User(request));
            _logger.LogInformation("User created {UserId}", user.Id);
            return user;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to create user {Email}", request.Email);
            throw;
        }
    }
}

// ❌ BAD: String interpolation
_logger.LogInformation($"Fetching user {userId}");  // Not structured
```

---

## Summary

1. **PascalCase** for classes/methods; **camelCase** for local variables
2. **Private fields** with underscore prefix: `_userRepository`
3. **Enable nullable reference types** — use `?` for nullable
4. **Async all the way** — avoid `.Result` and `.Wait()`
5. **LINQ for collections** — avoid manual loops
6. **Constructor injection** — not service locator
7. **Include related entities** — prevent N+1 queries
8. **Records for DTOs** — immutable data transfer objects
9. **Pattern matching** — modern switch expressions
10. **Structured logging** — use ILogger with templates
