# Flutter Testing Practices

## 1. Test Structure

```
test/
├── unit/          # Models, repositories, services
├── widget/        # Pages, widgets
├── integration/   # User flows
└── golden/        # Visual regression
```

---

## 2. Unit Tests

**Pattern:**
```dart
void main() {
  late SystemUnderTest sut;
  late MockDependency mock;

  setUp(() {
    mock = MockDependency();
    sut = SystemUnderTest(mock);
  });

  group('ClassName.methodName', () {
    test('returns expected when condition', () async {
      // Arrange
      when(() => mock.method(arg)).thenAnswer((_) async => result);
      
      // Act
      final result = await sut.method(arg);
      
      // Assert
      expect(result, equals(expected));
      verify(() => mock.method(arg)).called(1);
    });

    test('throws Exception when condition', () async {
      when(() => mock.method(arg)).thenThrow(Exception('error'));
      expect(() => sut.method(arg), throwsA(isA<AppException>()));
    });
  });
}
```

---

## 3. Widget Tests

**Basic:**
```dart
testWidgets('description', (tester) async {
  // Arrange
  await tester.pumpWidget(MaterialApp(home: MyWidget()));
  
  // Assert
  expect(find.text('Hello'), findsOneWidget);
  expect(find.byType(TextField), findsNWidgets(2));
});
```

**User Interaction:**
```dart
testWidgets('calls callback on tap', (tester) async {
  bool called = false;
  await tester.pumpWidget(
    MaterialApp(home: MyWidget(onTap: () => called = true)),
  );
  
  await tester.tap(find.byType(ElevatedButton));
  await tester.pump();
  
  expect(called, isTrue);
});
```

**With Riverpod:**
```dart
testWidgets('displays data from provider', (tester) async {
  final container = ProviderContainer(
    overrides: [
      myProvider.overrideWith(() => MockNotifier()..state = testData),
    ],
  );
  
  await tester.pumpWidget(
    UncontrolledProviderScope(
      container: container,
      child: MaterialApp(home: MyWidget()),
    ),
  );
  
  expect(find.text('Expected'), findsOneWidget);
});
```

**With BLoC:**
```dart
testWidgets('displays loading when state is loading', (tester) async {
  final mockBloc = MockMyBloc();
  when(() => mockBloc.state).thenReturn(LoadingState());
  when(() => mockBloc.stream).thenAnswer((_) => const Stream.empty());
  
  await tester.pumpWidget(
    MaterialApp(
      home: BlocProvider<MyBloc>(
        create: (_) => mockBloc,
        child: MyWidget(),
      ),
    ),
  );
  
  expect(find.byType(CircularProgressIndicator), findsOneWidget);
});
```

---

## 4. Integration Tests (Patrol)

```dart
patrolTest('user flow description', (PatrolTester $) async {
  await $.pumpWidgetAndSettle(const MyApp());
  
  // Navigate
  await $(#loginButton).tap();
  
  // Enter data
  await $(#emailField).enterText('test@example.com');
  await $(#passwordField).enterText('password');
  
  // Submit
  await $(#submitButton).tap();
  
  // Verify
  await $.waitUntilVisible(find.text('Home'));
  expect($(#userGreeting).text, contains('Welcome'));
});

patrolTest('handles network error', (PatrolTester $) async {
  await $.native.disableWifi();
  await $.pumpWidgetAndSettle(const MyApp());
  
  await $('Refresh').tap();
  await $.waitUntilVisible(find.text('Network Error'));
  
  await $.native.enableWifi();
  await $('Retry').tap();
  await $.waitUntilVisible(find.byType(ListView));
});
```

---

## 5. Golden Tests

```dart
testGoldens('widget matches golden', (tester) async {
  await tester.pumpWidgetBuilder(
    MyWidget(data: testData),
    wrapper: materialAppWrapper(theme: ThemeData.light()),
  );
  
  await screenMatchesGolden(tester, 'my_widget_light');
});

testGoldens('responsive layouts', (tester) async {
  await tester.pumpWidgetBuilder(
    MyWidget(),
    surfaceSize: const Size(320, 568), // iPhone SE
  );
  await screenMatchesGolden(tester, 'my_widget_small');
  
  await tester.pumpWidgetBuilder(
    MyWidget(),
    surfaceSize: const Size(768, 1024), // iPad
  );
  await screenMatchesGolden(tester, 'my_widget_tablet');
});
```

---

## 6. Test Helpers

```dart
// Widget wrapper
Widget createTestWidget(Widget child) {
  return ProviderScope(
    child: MaterialApp(home: Scaffold(body: child)),
  );
}

// Mock data builders
User createTestUser({int id = 1, String name = 'Test'}) {
  return User(id: id, name: name);
}

// Extensions
extension TesterExtensions on WidgetTester {
  Future<void> pumpUntilFound(
    Finder finder, 
    {Duration timeout = const Duration(seconds: 10)}
  ) async {
    final timer = Timer(timeout, () => throw TimeoutException('Not found'));
    while (!any(finder)) await pump();
    timer.cancel();
  }
}
```

---

## 7. Mocking (Mocktail)

```dart
class MockRepository extends Mock implements Repository {}

test('example', () async {
  final mock = MockRepository();
  
  // Setup
  when(() => mock.method(arg)).thenAnswer((_) async => result);
  
  // Execute
  final result = await mock.method(arg);
  
  // Verify
  expect(result, equals(expected));
  verify(() => mock.method(arg)).called(1);
  verifyNever(() => mock.otherMethod(any()));
  
  // Verify order
  verifyInOrder([
    () => mock.method1(),
    () => mock.method2(),
  ]);
});
```

---

## 8. Test Coverage

```bash
# Generate coverage
flutter test --coverage
genhtml coverage/lcov.info -o coverage/html

# Minimum: 80%
```

---

## 9. Best Practices

**AAA Pattern:**
```dart
test('description', () {
  // Arrange - setup
  final data = createTestData();
  
  // Act - execute
  final result = processData(data);
  
  // Assert - verify
  expect(result, expected);
});
```

**Test Naming:**
```dart
// ✅ test('getUser returns user when id exists')
// ✅ test('createOrder throws ValidationError when items empty')
// ❌ test('test1')
// ❌ test('it works')
```

**One Assertion Focus:**
```dart
// ✅ Separate tests for each behavior
test('getUser returns correct name', () { });
test('updateUser changes name', () { });
test('deleteUser removes user', () { });

// ❌ Testing multiple things in one test
test('user service methods work', () {
  // tests getUser, updateUser, deleteUser
});
```

**Mock Only at Boundaries:**
- ✅ Mock repositories, APIs, external services
- ❌ Don't mock domain logic, validators, formatters

---

## 10. Platform-Specific Tests

```dart
testWidgets('displays iOS picker on iOS', (tester) async {
  debugDefaultTargetPlatformOverride = TargetPlatform.iOS;
  
  await tester.pumpWidget(MaterialApp(home: MyWidget()));
  await tester.tap(find.byType(MyWidget));
  await tester.pumpAndSettle();
  
  expect(find.byType(CupertinoDatePicker), findsOneWidget);
  
  debugDefaultTargetPlatformOverride = null;
});
```

---

## 11. Testing Checklist

- [ ] Unit tests for all business logic
- [ ] Widget tests for all custom widgets
- [ ] Integration tests for critical flows
- [ ] Golden tests for visual regression
- [ ] Tests follow AAA pattern
- [ ] Test names describe behavior
- [ ] One assertion focus per test
- [ ] Mock only at system boundaries
- [ ] Coverage above 80%
- [ ] Tests pass on iOS and Android
- [ ] No flaky tests
- [ ] Fast execution (<5 minutes total)

## 12. CI/CD Integration

```yaml
# .github/workflows/flutter_test.yml
name: Flutter Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: subosito/flutter-action@v2
        with:
          flutter-version: '3.x'
      
      - name: Install dependencies
        run: flutter pub get
      
      - name: Analyze
        run: flutter analyze
      
      - name: Run tests
        run: flutter test --coverage
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: coverage/lcov.info
```

---

## Remember

1. **Test behavior**, not implementation
2. **User perspective** — interact like a user would
3. **Fast tests** — unit tests should run in milliseconds
4. **Isolated tests** — no dependencies between tests
5. **Both platforms** — test on iOS and Android
6. **No flaky tests** — fix or delete unreliable tests
