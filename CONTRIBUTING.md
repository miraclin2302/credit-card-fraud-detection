# Contributing to FraudNet-X

Thank you for your interest in contributing to FraudNet-X! This document provides guidelines for contributing to the project.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the bug
- Steps to reproduce
- Expected behavior
- Actual behavior
- System information (OS, Python version, etc.)

### Suggesting Enhancements

For feature requests:
- Describe the feature and its benefits
- Provide use cases
- Consider backward compatibility

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes**
4. **Add tests** for new functionality
5. **Ensure all tests pass**: `pytest tests/ -v`
6. **Update documentation** if needed
7. **Commit with clear messages**: `git commit -m "Add feature: description"`
8. **Push to your fork**: `git push origin feature/your-feature-name`
9. **Create a Pull Request**

## Code Standards

### Python Style
- Follow PEP 8
- Use type hints where possible
- Add docstrings for all functions/classes
- Keep functions focused and simple

### Code Example
```python
def calculate_risk_score(
    fraud_probability: float,
    anomaly_score: float
) -> float:
    """
    Calculate combined risk score.
    
    Args:
        fraud_probability: Probability of fraud (0-1)
        anomaly_score: Anomaly score from autoencoder (0-1)
        
    Returns:
        Risk score in 0-100 range
    """
    return (fraud_probability * 50 + anomaly_score * 50)
```

### Testing
- Write unit tests for new features
- Aim for >80% code coverage
- Test edge cases

### Documentation
- Update README.md for major features
- Add docstrings to all public functions
- Include usage examples

## Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/fraudnet-x.git
cd fraudnet-x

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov black flake8
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_risk_engine.py -v
```

## Code Formatting

```bash
# Format code with black
black src/ api/ dashboard/

# Check style with flake8
flake8 src/ api/ dashboard/
```

## Areas for Contribution

### High Priority
- [ ] Implement streaming data integration (Kafka)
- [ ] Add more graph algorithms
- [ ] Improve LSTM architecture
- [ ] Add A/B testing framework

### Medium Priority
- [ ] Additional drift detection methods
- [ ] More visualization options
- [ ] Database integration
- [ ] Cloud deployment guides

### Documentation
- [ ] More usage examples
- [ ] Video tutorials
- [ ] Architecture deep-dives
- [ ] Performance optimization guide

## Questions?

Feel free to:
- Open an issue for discussion
- Email: your.email@example.com
- Join our community chat (if available)

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

---

Thank you for making FraudNet-X better! 🚀
