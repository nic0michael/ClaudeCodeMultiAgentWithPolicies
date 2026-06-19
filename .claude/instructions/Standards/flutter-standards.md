# Flutter Coding Standards

Production Flutter standards for iOS/Android. Dart 3.0+, clean architecture, Riverpod/BLoC.

---

## 1. Project Structure

```
lib/
├── core/
│   ├── constants/
│   ├── errors/
│   ├── network/
│   └── theme/
├── features/
│   ├── auth/
│   │   ├── data/
│   │   │   ├── models/
│   │   │   └── repositories/
│   │   ├── domain/
│   │   │   ├── entities/
│   │   │   └── repositories/
│   │   └── presentation/
│   │       ├── pages/
│   │       ├── widgets/
│   │       └── providers/
│   └── orders/
│       └── ...
└── main.dart
```

---

## 2. Widget Design

```dart
// ❌ BAD — doing too much (50+ lines in one widget)
class UserProfilePage extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Profile')),
      body: Column(children: [ /* 50+ lines... */ ]),
    );
  }
}

// ✅ GOOD — extracted widgets
class UserProfilePage extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Profile')),
      body: Column(children: [
        const UserAvatar(),
        const UserInfo(),
        const UserActions(),
        const Divider(),
        const UserOrders(),
      ]),
    );
  }
}

// ✅ GOOD — stateless when possible
class UserCard extends StatelessWidget {
  final User user;
  final VoidCallback onTap;

  const UserCard({required this.user, required this.onTap, super.key});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(title: Text(user.name), subtitle: Text(user.email), onTap: onTap),
    );
  }
}

// ✅ GOOD — const reduces rebuilds
Widget build(BuildContext context) {
  return const Text('Hello');
}
```

---

## 3. State Management

**Riverpod for Simple State:**
```dart
// Provider definition
@riverpod
class UserNotifier extends _$UserNotifier {
  @override
  Future<User?> build() async => null;

  Future<void> login(String email, String password) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      return await ref.read(authRepositoryProvider).login(email, password);
    });
  }

  void logout() => state = const AsyncData(null);
}

// Usage
class LoginPage extends ConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final userState = ref.watch(userNotifierProvider);
    return userState.when(
      data: (user) => user != null ? HomePage() : LoginForm(),
      loading: () => const CircularProgressIndicator(),
      error: (error, stack) => ErrorWidget(error.toString()),
    );
  }
}
```

**BLoC for Complex Features:**
```dart
// Event
sealed class OrderEvent {}
class LoadOrders extends OrderEvent {}
class CreateOrder extends OrderEvent { final OrderRequest request; CreateOrder(this.request); }

// State
sealed class OrderState {}
class OrderInitial extends OrderState {}
class OrderLoading extends OrderState {}
class OrderLoaded extends OrderState { final List<Order> orders; OrderLoaded(this.orders); }
class OrderError extends OrderState { final String message; OrderError(this.message); }

// BLoC
class OrderBloc extends Bloc<OrderEvent, OrderState> {
  final OrderRepository _repository;

  OrderBloc(this._repository) : super(OrderInitial()) {
    on<LoadOrders>(_onLoadOrders);
    on<CreateOrder>(_onCreateOrder);
  }

  Future<void> _onLoadOrders(LoadOrders event, Emitter<OrderState> emit) async {
    emit(OrderLoading());
    try {
      final orders = await _repository.getOrders();
      emit(OrderLoaded(orders));
    } catch (e) {
      emit(OrderError(e.toString()));
    }
  }
}

// Usage
class OrdersPage extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return BlocBuilder<OrderBloc, OrderState>(
      builder: (context, state) {
        return switch (state) {
          OrderInitial() => const SizedBox.shrink(),
          OrderLoading() => const CircularProgressIndicator(),
          OrderLoaded(:final orders) => OrderList(orders: orders),
          OrderError(:final message) => ErrorWidget(message),
        };
      },
    );
  }
}
```

---

## 4. Data Models with Freezed

```dart
import 'package:freezed_annotation/freezed_annotation.dart';

part 'user.freezed.dart';
part 'user.g.dart';

@freezed
class User with _$User {
  const factory User({
    required int id,
    required String name,
    required String email,
    DateTime? lastLogin,
  }) = _User;

  factory User.fromJson(Map<String, dynamic> json) => _$UserFromJson(json);
}

// Usage
final user = User(id: 1, name: 'Alice', email: 'alice@example.com');
final updated = user.copyWith(lastLogin: DateTime.now());
```

---

## 5. API Integration with Dio

```dart
class ApiClient {
  final Dio _dio;

  ApiClient(this._dio) {
    _dio.options.baseUrl = 'https://api.example.com';
    _dio.options.connectTimeout = const Duration(seconds: 5);
    _dio.options.receiveTimeout = const Duration(seconds: 3);
    
    _dio.interceptors.add(LogInterceptor());
    _dio.interceptors.add(_authInterceptor());
  }

  Interceptor _authInterceptor() {
    return InterceptorsWrapper(
      onRequest: (options, handler) async {
        final token = await _getToken();
        if (token != null) options.headers['Authorization'] = 'Bearer $token';
        handler.next(options);
      },
      onError: (error, handler) async {
        if (error.response?.statusCode == 401) { /* Handle token refresh */ }
        handler.next(error);
      },
    );
  }

  Future<List<User>> getUsers() async {
    final response = await _dio.get('/users');
    return (response.data as List).map((json) => User.fromJson(json)).toList();
  }
}
```

---

## 6. Error Handling

```dart
// Custom exceptions
class AppException implements Exception {
  final String message;
  final String? code;
  AppException(this.message, {this.code});
  @override
  String toString() => message;
}

class NetworkException extends AppException {
  NetworkException(super.message);
}

class ValidationException extends AppException {
  ValidationException(super.message);
}

// Repository with error handling
class UserRepository {
  final ApiClient _apiClient;
  UserRepository(this._apiClient);

  Future<User> getUser(int id) async {
    try {
      return await _apiClient.getUser(id);
    } on DioException catch (e) {
      if (e.type == DioExceptionType.connectionTimeout) {
        throw NetworkException('Connection timeout');
      }
      if (e.response?.statusCode == 404) {
        throw AppException('User not found', code: 'USER_NOT_FOUND');
      }
      throw AppException('Failed to fetch user');
    }
  }
}
```

---

## 7. Null Safety

```dart
// ✅ GOOD — proper null safety
class User {
  final String name;
  final String? nickname;  // Can be null
  final int age;

  User({required this.name, this.nickname, required this.age});

  String getDisplayName() => nickname ?? name;  // Null-coalescing
}

// Optional chaining
final city = user?.address?.city;

// Null assertion (use sparingly)
final id = userId!;  // Only if 100% sure it's not null
```

---

## 8. Performance

```dart
// ❌ BAD — rebuilds every time
Widget build(BuildContext context) {
  return Column(children: [Text('Title'), UserList()]);
}

// ✅ GOOD — const prevents rebuilds
Widget build(BuildContext context) {
  return Column(children: [const Text('Title'), UserList()]);  // Only UserList rebuilds
}

// ✅ GOOD — keys preserve state
ListView.builder(
  itemCount: items.length,
  itemBuilder: (context, index) {
    return ItemWidget(
      key: ValueKey(items[index].id),  // Preserve state when list changes
      item: items[index],
    );
  },
)

// ✅ GOOD — ListView.builder for large lists
ListView.builder(
  itemCount: 1000,
  itemBuilder: (context, index) => ListTile(title: Text('Item $index')),
)

// ❌ BAD — builds all items at once
ListView(children: List.generate(1000, (index) => ListTile(title: Text('Item $index'))))
```

---

## 9. Platform-Specific Code

```dart
import 'dart:io' show Platform;

// ✅ GOOD — platform checks
Widget build(BuildContext context) {
  if (Platform.isIOS) {
    return CupertinoButton(onPressed: onTap, child: const Text('Tap'));
  }
  return ElevatedButton(onPressed: onTap, child: const Text('Tap'));
}

// Adaptive widgets
final button = Platform.isIOS
    ? CupertinoButton(onPressed: onTap, child: const Text('Tap'))
    : ElevatedButton(onPressed: onTap, child: const Text('Tap'));
```

---

## 10. Navigation

```dart
// Router configuration
final router = GoRouter(
  routes: [
    GoRoute(
      path: '/',
      builder: (context, state) => const HomePage(),
      routes: [
        GoRoute(
          path: 'user/:id',
          builder: (context, state) {
            final id = int.parse(state.pathParameters['id']!);
            return UserPage(userId: id);
          },
        ),
      ],
    ),
  ],
);

// Navigation
context.go('/user/123');
context.push('/settings');
context.pop();
```

---

## 11. Code Quality Rules

**Naming:**
- **Classes**: `PascalCase` — `UserService`, `OrderPage`
- **Variables/methods**: `camelCase` — `userName`, `fetchOrders()`
- **Constants**: `lowerCamelCase` — `const maxRetries = 3;`
- **Private**: `_leadingUnderscore` — `_privateMethod()`
- **Files**: `snake_case` — `user_service.dart`, `order_page.dart`

**Formatting:**
```dart
// ✅ GOOD — proper formatting
final user = User(id: 1, name: 'Alice', email: 'alice@example.com');

// Use trailing commas for multi-line
final items = ['item1', 'item2', 'item3',];  // Trailing comma enables auto-formatting
```

**Analysis Options:**
```yaml
# analysis_options.yaml
include: package:flutter_lints/flutter.yaml

linter:
  rules:
    - always_declare_return_types
    - always_use_package_imports
    - avoid_print
    - prefer_const_constructors
    - prefer_const_declarations
    - prefer_final_fields
    - prefer_final_locals
    - sort_child_properties_last
    - use_key_in_widget_constructors
```

---

## 12. Dependency Injection with Riverpod

```dart
// Repository provider
@riverpod
UserRepository userRepository(UserRepositoryRef ref) {
  final apiClient = ref.watch(apiClientProvider);
  return UserRepository(apiClient);
}

// Service provider
@riverpod
UserService userService(UserServiceRef ref) {
  final repository = ref.watch(userRepositoryProvider);
  return UserService(repository);
}

// Usage in widget
class UserPage extends ConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final service = ref.watch(userServiceProvider);
    // Use service
  }
}
```

---

## 13. Standards Checklist

- [ ] Widgets under 100 lines (extract if larger)
- [ ] Use `const` constructors wherever possible
- [ ] StatelessWidget by default
- [ ] Riverpod for state, BLoC for complex features
- [ ] Freezed for immutable data models
- [ ] Dio with interceptors for API calls
- [ ] Custom exception hierarchy
- [ ] Null-safe code (no `!` unless justified)
- [ ] Keys for stateful lists
- [ ] Platform checks for iOS/Android differences
- [ ] Go_router for navigation
- [ ] Trailing commas for auto-formatting
- [ ] Run `flutter analyze` with no errors
- [ ] Test on both iOS and Android
