# Chatchat Server Tests

Enterprise-grade test suite for the Chatchat server.

## Structure

```
tests/
├── fixtures/       # Shared test fixtures
├── factories/      # Test data factories
├── mocks/          # Mock objects and stubs
├── unit/           # Unit tests (fast, isolated)
└── integration/    # Integration tests (slower, with dependencies)
```

## Running Tests

### Run all tests
```bash
pytest
```

### Run specific test categories
```bash
pytest -m unit              # Unit tests only
pytest -m integration       # Integration tests only
pytest -m "not slow"        # Skip slow tests
```

### Run tests for specific modules
```bash
pytest tests/unit/api/      # API unit tests
pytest tests/unit/chat/     # Chat unit tests
pytest tests/integration/   # All integration tests
```

### Run with coverage
```bash
pytest --cov=chatchat --cov-report=html
```

### Run in watch mode
```bash
pytest-watch
```

## Test Categories

### Unit Tests (`tests/unit/`)
- Fast execution (< 1s per test)
- No external dependencies
- Use mocks for all external services
- Test single functions/classes in isolation

### Integration Tests (`tests/integration/`)
- Test multiple components together
- May use real services (databases, APIs)
- Slower execution
- Test realistic workflows

## Writing Tests

### Test Naming
- Files: `test_<module>.py`
- Classes: `Test<Feature>`
- Functions: `test_<behavior>_<condition>_<expected_result>`

Example:
```python
def test_create_kb_returns_error_when_name_invalid():
    pass
```

### Using Fixtures
```python
def test_api_endpoint(async_client, mock_llm):
    response = await async_client.post("/api/endpoint")
    assert response.status_code == 200
```

### Using Factories
```python
from tests.factories import ChatRequestFactory

def test_chat_endpoint():
    request = ChatRequestFactory.build(query="test")
    assert request.query == "test"
```

### Using Mocks
```python
from tests.mocks import MockLLM

def test_chat_with_mock_llm(monkeypatch):
    monkeypatch.setattr("module.get_llm", lambda: MockLLM())
    # test code
```

## Best Practices

1. **Keep tests independent** - Each test should run in isolation
2. **Use descriptive names** - Test names should describe behavior
3. **One assertion per test** - Focus on single behavior
4. **Arrange-Act-Assert** - Structure tests clearly
5. **Mock external dependencies** - Don't rely on external services in unit tests
6. **Use factories for test data** - Don't repeat data creation
7. **Clean up after tests** - Use fixtures with cleanup
8. **Test edge cases** - Don't just test happy paths

## Continuous Integration

Tests run automatically on:
- Every pull request
- Every commit to main branch
- Nightly builds

Required checks:
- All unit tests pass
- Code coverage > 80%
- No linter errors
