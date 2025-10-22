# Contributing to Cogniverse

Thank you for your interest in contributing to Cogniverse! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them get started
- Focus on constructive feedback
- Maintain a positive community

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. Create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version, etc.)
   - Logs or screenshots if applicable

### Suggesting Features

1. Open an issue with the `enhancement` label
2. Describe the feature and use case
3. Explain why it would be valuable
4. Discuss implementation approach if possible

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/cogniverse.git
   cd cogniverse
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make your changes**
   - Follow the coding standards (see below)
   - Write clear commit messages
   - Add tests if applicable
   - Update documentation

4. **Test your changes**
   ```bash
   # Backend tests
   cd backend
   pytest

   # Frontend tests
   cd frontend
   npm test
   ```

5. **Commit with descriptive message**
   ```bash
   git commit -m "Add feature: amazing new capability"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/amazing-feature
   ```

7. **Open a Pull Request**
   - Describe what you changed and why
   - Reference related issues
   - Request review from maintainers

## Development Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Dev dependencies
```

### Frontend

```bash
cd frontend
npm install
```

## Coding Standards

### Python (Backend)

- **Style**: Follow PEP 8
- **Type Hints**: Use type hints for function signatures
- **Docstrings**: Use Google-style docstrings
- **Formatting**: Use `black` for code formatting
- **Linting**: Use `pylint` and `mypy`

Example:
```python
from typing import List, Optional

async def process_document(
    file_path: str,
    chunk_size: int = 500,
    category: Optional[str] = None
) -> List[str]:
    """
    Process a document and return chunks.
    
    Args:
        file_path: Path to the document file
        chunk_size: Size of each chunk in characters
        category: Optional category for the document
        
    Returns:
        List of text chunks
        
    Raises:
        ValueError: If file_path is invalid
    """
    # Implementation
    pass
```

### JavaScript/Vue (Frontend)

- **Style**: Follow Vue.js Style Guide
- **Formatting**: Use Prettier
- **Linting**: Use ESLint
- **Naming**: Use camelCase for variables, PascalCase for components

Example:
```vue
<script>
import { ref, onMounted } from 'vue'

export default {
  name: 'MyComponent',
  
  setup() {
    const documents = ref([])
    
    const fetchDocuments = async () => {
      // Implementation
    }
    
    onMounted(() => {
      fetchDocuments()
    })
    
    return {
      documents,
      fetchDocuments
    }
  }
}
</script>
```

## Project Structure

```
cogniverse-v1/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configuration
│   ├── database/            # Database models
│   └── services/            # Business logic
├── frontend/
│   ├── src/
│   │   ├── App.vue         # Main component
│   │   ├── components/     # Vue components
│   │   └── utils/          # Utilities
│   └── public/             # Static assets
└── docs/                   # Documentation
```

## Testing

### Backend Tests

```bash
cd backend
pytest tests/ -v
```

Write tests for:
- Service methods
- API endpoints
- Utility functions
- Error handling

### Frontend Tests

```bash
cd frontend
npm test
```

Write tests for:
- Component rendering
- User interactions
- API calls
- State management

## Documentation

- Update README.md for user-facing changes
- Update ARCHITECTURE.md for technical changes
- Add JSDoc/docstrings for new functions
- Include examples in API_EXAMPLES.md

## Commit Messages

Follow conventional commits:

- `feat: Add streaming support for queries`
- `fix: Resolve vector search timeout issue`
- `docs: Update API documentation`
- `style: Format code with black`
- `refactor: Simplify context merging logic`
- `test: Add tests for document service`
- `chore: Update dependencies`

## Review Process

1. **Automated Checks**: CI/CD runs tests and linting
2. **Code Review**: Maintainer reviews the code
3. **Feedback**: Address any requested changes
4. **Approval**: Once approved, PR will be merged
5. **Release**: Changes included in next release

## Areas for Contribution

### Priority Areas

- [ ] Add more document formats (HTML, Markdown, CSV)
- [ ] Implement caching for embeddings
- [ ] Add authentication and authorization
- [ ] Improve error handling and logging
- [ ] Add comprehensive test coverage
- [ ] Implement query rewriting for better retrieval
- [ ] Add Neo4j graph integration
- [ ] Create mobile-responsive UI improvements

### Documentation

- [ ] Video tutorials
- [ ] More API examples
- [ ] Deployment guides for different platforms
- [ ] Troubleshooting guides
- [ ] FAQ

### Infrastructure

- [ ] Kubernetes deployment files
- [ ] Terraform scripts
- [ ] CI/CD pipelines
- [ ] Performance benchmarks
- [ ] Load testing

## Questions?

- Open an issue with the `question` label
- Join our Discord community (coming soon)
- Email the maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Cogniverse! 🎉

