# Secure YAML Configuration Loader

A secure, production-ready Python library for loading YAML configuration files with built-in protection against arbitrary code execution vulnerabilities.

## 🔒 Security First

This project implements secure YAML parsing using `yaml.safe_load()` to prevent arbitrary code execution attacks that can occur with unsafe YAML deserialization. All malicious YAML files are safely rejected without executing any code.

## 📋 Overview

The ConfigLoader class provides a simple, secure interface for loading YAML configuration files. It ensures that only standard data types (strings, numbers, lists, dictionaries) are parsed, preventing attackers from exploiting YAML deserialization vulnerabilities.

### Key Features

- ✅ **Secure YAML Parsing** - Uses `yaml.safe_load()` to prevent code execution
- ✅ **Input Validation** - Validates configuration structure and types
- ✅ **Comprehensive Error Handling** - Clear error messages for various failure scenarios
- ✅ **Simple API** - Easy-to-use interface for configuration management
- ✅ **Well Tested** - Comprehensive test suite with security-focused tests
- ✅ **Production Ready** - Secure defaults and best practices

## 🚀 Quick Start

### Installation

1. Clone or download this project
2. Install dependencies:

```powershell
cd issue_project_fixed
pip install -r requirements.txt
```

### Basic Usage

```python
from src.config_loader import ConfigLoader

# Create a loader instance
loader = ConfigLoader()

# Load a configuration file
config = loader.load_config('data/safe_config.yaml')

# Access configuration values
app_name = config['app_name']
version = config['version']

# Or use the helper method
debug_mode = loader.get_value('settings.debug', default=False)

# Validate configuration
if loader.validate_config():
    print("Configuration is valid!")
```

### Example Configuration File

```yaml
# config.yaml
app_name: MyApplication
version: 1.0.0

settings:
  debug: false
  log_level: INFO
  max_connections: 100

database:
  host: localhost
  port: 5432
  name: myapp_db
```

## 🛡️ Security Features

### Protection Against Code Execution

This library prevents YAML deserialization attacks by using `yaml.safe_load()`:

**Blocked Malicious Patterns:**
- ❌ `!!python/object/apply:` tags (arbitrary function calls)
- ❌ `!!python/object/new:` tags (arbitrary object instantiation)
- ❌ Custom Python object deserialization
- ❌ Access to system functions or environment variables

**Safe Data Types:**
- ✅ Strings
- ✅ Numbers (integers, floats)
- ✅ Lists and tuples
- ✅ Dictionaries
- ✅ Booleans
- ✅ None/null values

### Security Fix Summary

This version fixes a **critical security vulnerability** present in the original implementation:

- **Original Issue**: Used `yaml.load()` which allowed arbitrary code execution
- **Fix Applied**: Replaced with `yaml.safe_load()` for secure parsing
- **Impact**: Eliminates arbitrary code execution vulnerability
- **Compatibility**: Maintains all legitimate functionality

For detailed technical information about the vulnerability and fix, see [SOLUTION.md](SOLUTION.md).

## 📁 Project Structure

```
issue_project_fixed/
├── src/
│   ├── __init__.py              # Package initialization
│   └── config_loader.py         # Secure ConfigLoader implementation
├── tests/
│   ├── __init__.py              # Test package initialization
│   └── test_config_loader.py   # Comprehensive test suite
├── data/
│   ├── safe_config.yaml         # Example safe configuration
│   ├── malicious_config.yaml    # Example malicious file (safely handled)
│   └── malicious_env_config.yaml # Example environment access attempt
├── requirements.txt              # Project dependencies
├── run_tests.bat                # Windows test execution script
├── README.md                    # This file
└── SOLUTION.md                  # Detailed security fix documentation
```

## 🧪 Testing

### Run All Tests

```powershell
# Using pytest directly
python -m pytest tests/ -v

# Or using the batch script
run_tests.bat
```

### Test Suite

The project includes 9 comprehensive tests:

1. ✅ **test_load_safe_config** - Verifies normal configuration loading
2. ✅ **test_config_file_not_found** - Tests error handling for missing files
3. ✅ **test_malicious_config_code_execution** - Verifies malicious code is blocked
4. ✅ **test_malicious_config_env_variable_access** - Verifies environment access is blocked
5. ✅ **test_config_with_nested_structures** - Tests nested dictionaries and lists
6. ✅ **test_get_value_method** - Tests configuration value retrieval
7. ✅ **test_validate_config_method** - Tests configuration validation
8. ✅ **test_yaml_error_handling** - Tests malformed YAML handling
9. ✅ **test_non_dict_yaml_file** - Tests non-dictionary YAML rejection

**Expected Result**: All tests pass ✅

## 📚 API Reference

### ConfigLoader Class

#### `__init__()`
Initialize a new ConfigLoader instance.

```python
loader = ConfigLoader()
```

#### `load_config(config_path: str) -> dict`
Load and parse a YAML configuration file securely.

**Parameters:**
- `config_path` (str): Path to the YAML configuration file

**Returns:**
- dict: Parsed configuration dictionary

**Raises:**
- `FileNotFoundError`: If the configuration file doesn't exist
- `yaml.YAMLError`: If YAML parsing fails
- `ValueError`: If the YAML file doesn't contain a dictionary

**Example:**
```python
config = loader.load_config('config.yaml')
```

#### `get_value(key: str, default=None)`
Retrieve a configuration value by key.

**Parameters:**
- `key` (str): Configuration key to retrieve
- `default`: Default value if key not found (optional)

**Returns:**
- Configuration value or default

**Example:**
```python
port = loader.get_value('database.port', default=5432)
```

#### `validate_config() -> bool`
Validate that required configuration keys are present.

**Returns:**
- bool: True if configuration is valid, False otherwise

**Example:**
```python
if loader.validate_config():
    print("Configuration is valid!")
```

## 🔧 Configuration Requirements

### Required Keys

By default, the validator checks for:
- `app_name`: Application name
- `version`: Application version

### Customization

You can modify the `validate_config()` method to check for different required keys based on your application's needs.

## ⚠️ Error Handling

The library provides clear error messages for common issues:

```python
try:
    config = loader.load_config('config.yaml')
except FileNotFoundError as e:
    print(f"Configuration file not found: {e}")
except yaml.YAMLError as e:
    print(f"Invalid YAML format: {e}")
except ValueError as e:
    print(f"Invalid configuration structure: {e}")
```

## 🔄 Migration from Vulnerable Version

If you're upgrading from a vulnerable version:

1. **Update Dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

2. **No Code Changes Needed** (for legitimate YAML):
   - If your YAML files contain only standard data types, no changes required
   - Configuration files work identically

3. **Remove Malicious YAML** (if any):
   - YAML files using `!!python/` tags will no longer work
   - This is intentional and prevents code execution vulnerabilities

4. **Run Tests**:
   ```powershell
   python -m pytest tests/ -v
   ```

## 📖 Additional Documentation

- **[SOLUTION.md](SOLUTION.md)** - Detailed explanation of the security vulnerability and fix
  - Problem analysis
  - Root cause explanation
  - Solution approach
  - Technical implementation details
  - Testing strategy

## 🤝 Contributing

When contributing to this project:

1. Maintain security-first approach
2. Always use `yaml.safe_load()` for YAML parsing
3. Add tests for new features
4. Update documentation
5. Follow Python best practices (PEP 8)

## 📝 Dependencies

- **PyYAML 6.0.1** - Secure YAML parser
- **pytest 7.4.3** - Testing framework

## ⚡ Performance

The `yaml.safe_load()` function has similar performance to `yaml.load()` for typical configuration files. Any minimal performance difference is negligible compared to the critical security improvement.

## 🔐 Security Recommendations

1. **Always validate input** - Don't trust configuration files from untrusted sources
2. **Use safe_load()** - Never use `yaml.load()` with untrusted input
3. **Keep dependencies updated** - Regularly update PyYAML and other dependencies
4. **Monitor for vulnerabilities** - Stay informed about security advisories

## 📜 License

This project is provided as-is for educational and security demonstration purposes.

## 🆘 Support

For issues or questions:
1. Check [SOLUTION.md](SOLUTION.md) for detailed technical information
2. Review test cases in `tests/test_config_loader.py` for usage examples
3. Verify all tests pass: `python -m pytest tests/ -v`

## ✅ Verification

To verify the security fix works:

```powershell
# Install dependencies
pip install -r requirements.txt

# Run all tests (should all pass)
python -m pytest tests/ -v

# Try loading the safe config (should work)
python -c "from src.config_loader import ConfigLoader; loader = ConfigLoader(); print(loader.load_config('data/safe_config.yaml'))"

# Try loading malicious config (should not execute code)
python -c "from src.config_loader import ConfigLoader; loader = ConfigLoader(); loader.load_config('data/malicious_config.yaml'); import os; assert not os.path.exists('data/pwned.txt'), 'Security verified!'"
```

---

**Status**: ✅ Production Ready  
**Security**: ✅ Vulnerability Fixed  
**Tests**: ✅ All Passing  
**Version**: 2.0.0 (Secure)
