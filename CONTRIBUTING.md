# Contributing to AV-Security-Data-Poisoning

Thank you for considering contributing to this research project! We welcome contributions from the community to improve autonomous vehicle security research.

## Code of Conduct

This project adheres to a code of conduct based on respect, professionalism, and constructive collaboration. By participating, you agree to uphold these values.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- A clear, descriptive title
- Steps to reproduce the bug
- Expected vs. actual behavior
- Environment details (OS, Python version, GPU, etc.)
- Relevant logs or error messages

### Suggesting Enhancements

For feature requests or enhancements:
- Open an issue with a clear description
- Explain the motivation and use case
- Describe the proposed solution
- Consider alternatives and tradeoffs

### Pull Requests

We use a **feature branch workflow** with pull requests:

1. **Fork the repository**
2. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/attack-gps-spoofing
   ```

3. **Make your changes** following our coding standards

4. **Write tests** for your changes:
   - Unit tests for new functions/classes
   - Integration tests for multi-module interactions
   - Aim for >80% code coverage

5. **Run the test suite**:
   ```bash
   pytest tests/
   pytest --cov=src tests/  # Check coverage
   ```

6. **Format your code**:
   ```bash
   black src/ tests/
   isort src/ tests/
   ```

7. **Run linters**:
   ```bash
   flake8 src/ tests/
   mypy src/
   ```

8. **Commit your changes** with clear, descriptive messages:
   ```bash
   git commit -m "Add GPS spoofing attack implementation

   - Implement GPS signal manipulation
   - Add unit tests with >80% coverage
   - Document attack methodology
   - Add configuration examples"
   ```

9. **Push to your fork**:
   ```bash
   git push origin feature/attack-gps-spoofing
   ```

10. **Create a Pull Request** with:
    - Clear title and description
    - Reference to related issues (#123)
    - Summary of changes
    - Testing performed
    - Screenshots/results (if applicable)

## Development Setup

### Prerequisites

- Python 3.9+
- CUDA 11.8+ (for GPU acceleration)
- Docker (recommended)
- 32GB+ RAM
- GPU with 8GB+ VRAM

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/AV-Security-Data-Poisoning.git
cd AV-Security-Data-Poisoning

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r docker/requirements.txt

# Install pre-commit hooks
pre-commit install
```

### Docker Setup (Recommended)

```bash
# Build Docker image
docker build -t av-security:latest -f docker/Dockerfile .

# Run container
docker-compose up

# Or run specific commands
docker run --gpus all -v $(pwd):/workspace av-security:latest pytest tests/
```

## Coding Standards

### Python Style

- **PEP 8** compliance (enforced by `black` and `flake8`)
- **Type hints** for all function signatures
- **Docstrings** for all public functions/classes (Google style)
- **Line length**: 88 characters (black default)

Example:

```python
def generate_attack(
    input_data: torch.Tensor,
    epsilon: float = 0.031,
    target_class: int = 0
) -> torch.Tensor:
    """
    Generate adversarial perturbations for input data.

    Args:
        input_data: Clean input images (B, C, H, W)
        epsilon: Perturbation budget (L-infinity norm)
        target_class: Target class for misclassification

    Returns:
        Adversarial examples with same shape as input

    Raises:
        ValueError: If epsilon is negative
    """
    if epsilon < 0:
        raise ValueError("epsilon must be non-negative")

    # Implementation...
    return adversarial_data
```

### Testing Standards

- **>80% code coverage** for all new code
- **Unit tests** for individual functions
- **Integration tests** for multi-module interactions
- **Scenario tests** for end-to-end workflows
- Use **pytest fixtures** for test data
- Use **parametrize** for testing multiple inputs

Example:

```python
import pytest
import torch

@pytest.fixture
def sample_images():
    """Fixture providing sample images for testing."""
    return torch.randn(4, 3, 224, 224)

@pytest.mark.parametrize("epsilon", [0.01, 0.03, 0.1])
def test_adversarial_generation(sample_images, epsilon):
    """Test adversarial generation with different epsilon values."""
    attack = AdversarialPatch(config={"epsilon": epsilon})
    adv_images = attack.generate(sample_images)

    assert adv_images.shape == sample_images.shape
    perturbation = torch.abs(adv_images - sample_images).max()
    assert perturbation <= epsilon
```

### Documentation Standards

- **README.md**: Project overview, quick start
- **Docstrings**: All public APIs documented
- **Type hints**: All function signatures
- **Comments**: Complex logic explained
- **Examples**: Usage examples in docstrings
- **Citations**: Research papers cited in docstrings

## Project Structure

Follow the established project structure:

```
src/
├── attacks/         # Attack implementations
├── defenses/        # Defense implementations
├── perception/      # Perception models
├── simulation/      # CARLA/SUMO interfaces
├── data/            # Data processing
├── models/          # Model training
└── utils/           # Utilities
```

## Commit Messages

Use clear, descriptive commit messages:

**Good**:
```
Add GPS spoofing attack implementation

- Implement GPS signal manipulation with configurable offset
- Add unit tests achieving 85% coverage
- Document attack methodology with citations
- Add YAML configuration example
```

**Bad**:
```
fix bug
update code
wip
```

## Review Process

1. **Automated checks**: CI/CD runs tests, linters, coverage
2. **Code review**: At least one maintainer reviews
3. **Testing**: Reviewer verifies tests are comprehensive
4. **Documentation**: Reviewer checks docs are updated
5. **Approval**: Maintainer approves and merges

## Testing Your Contribution

Before submitting a PR, ensure:

```bash
# Format code
black src/ tests/
isort src/ tests/

# Run linters
flake8 src/ tests/
mypy src/

# Run tests
pytest tests/ -v
pytest --cov=src --cov-report=html tests/

# Check coverage (should be >80%)
open htmlcov/index.html
```

## Adding New Attacks

To add a new attack:

1. **Create attack file** in `src/attacks/<category>/`
2. **Inherit from BaseAttack** and implement required methods
3. **Write unit tests** in `tests/unit/`
4. **Add configuration** in `config/attacks/`
5. **Document attack** in `docs/02-ATTACK-TAXONOMY.md`
6. **Add experiment** in `experiments/`

Example structure:

```python
from src.attacks.base_attack import BaseAttack

class MyNewAttack(BaseAttack):
    """
    Description of the attack.

    References:
        [1] Author et al. "Paper Title". Conference, Year.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Initialize attack-specific parameters

    def generate(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """Implement attack logic."""
        # Implementation...
        return attacked_data

    def evaluate_success(self, model, data, labels=None) -> float:
        """Evaluate attack success rate."""
        # Implementation...
        return success_rate
```

## Adding New Defenses

To add a new defense:

1. **Create defense file** in `src/defenses/<category>/`
2. **Inherit from BaseDefense** and implement required methods
3. **Write unit tests** in `tests/unit/`
4. **Add configuration** in `config/defenses/`
5. **Document defense** in `docs/07-DEFENSE-MECHANISMS.md`
6. **Evaluate effectiveness** in experiments

## Research Contributions

For research contributions (new datasets, evaluations, etc.):

1. **Ensure reproducibility**: Provide configs, seeds, scripts
2. **Document methodology**: Update relevant docs
3. **Cite references**: Add citations to relevant papers
4. **Share results**: Add results to `results/` with analysis

## Questions?

- **Open an issue** for general questions
- **Join discussions** in GitHub Discussions
- **Email maintainers** for sensitive topics

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to AV security research!**
