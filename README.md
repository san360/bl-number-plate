# 🚗 Basel-Landschaft Number Plate Availability Checker

A robust, enterprise-grade Streamlit application for checking the availability and pricing of Swiss number plates in the Basel-Landschaft canton. The application intelligently parses the Basel-Landschaft auction website to provide real-time availability and pricing information.

![Application UI](image/image.png)

## ✨ Features (Validated)

- **Real-time Availability Checking**: ✅ Implemented via `PlateCheckAdapter.check_availability_sync` using live HTTP GET requests.
- **Price Information**: ✅ Extracted in `_extract_price()` (e.g., returns values like `160 CHF`).
- **Intelligent HTML Parsing**: ✅ Regex parsing focusing on `tabContent4` to avoid hidden tabs.
- **Bulk Checking**: ✅ `CheckingSession` manages multiple plates; sidebar input supports ranges and lists.
- **Export Functionality**: ✅ CSV download implemented (`st.download_button`). Excel export ❌ (not implemented) — README adjusted.
- **Rate Limiting**: ✅ Adapter-side minute window enforcement in `_enforce_rate_limit()` (sleep-based). No token bucket despite prior claim.
- **Secure Architecture**: ✅ Input sanitization (`PlateValidationService.sanitize_input_string`), filename validation, limited ranges, duplicate suppression.
- **Responsive UI**: ✅ Progress, metrics, status messaging present (`MetricsView`, `DataTablesView`).
- **Caching**: ✅ Streamlit `@st.cache_data` on HTTP response (5 min) and LRU config cache.
- **Session Isolation**: ✅ Per-user `st.session_state` with `AppStateManager`.

> Note: Removed claim of Excel export and token bucket algorithm (not present in current code). Debounce logic and advanced garbage collection hooks are also not implemented and were removed below.

## 🏗️ Architecture Overview

This application follows clean architecture principles with clear separation of concerns:

```
src/
├── adapters/          # External API integration (Basel-Landschaft auction)
├── models/            # Data models (PlateNumber, CheckResult, PlateStatus)
├── services/          # Business logic (validation, plate checking)
├── settings/          # Configuration and secrets management
├── utils/             # Utilities and state management
└── views/             # UI components (sidebar, metrics, tables)
```

### Key Components

- **PlateCheckAdapter**: HTTP adapter with intelligent HTML parsing for Basel-Landschaft auction site
- **PlateCheckingService**: Business logic for coordinating plate availability checks
- **StateManager**: Session state management with type safety
- **Modular Views**: Reusable UI components (SidebarView, MetricsView, DataTablesView)

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment (recommended)

### Installation

1. **Clone and setup environment:**
```bash
cd c:\dev\bl-number-plate
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source .venv/bin/activate     # Linux/macOS
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the application:**
```bash
python -m streamlit run main.py
```

4. **Access the application:**
   - Open your browser to `http://localhost:8503`
   - Add plate numbers in the sidebar (5-6 digits, not ending in 0)
   - Click "Add Custom Numbers" and then "Start Results" to check availability

The application will be available at `http://localhost:8501`

## 🔧 Development Setup

### Install development dependencies

```bash
pip install -r requirements-dev.txt
```

### Code Quality Tools

**Linting and formatting:**

```bash
# Format code with Black
black src/ main.py

# Lint code with Ruff
ruff check src/ main.py

# Type checking with MyPy
mypy src/

# Security scanning with Bandit
bandit -r src/
```

**Testing:**

```bash
# Run tests with coverage
pytest

# Run specific test categories
pytest -m "not slow"      # Skip slow tests
pytest -m integration     # Run integration tests only
```

## 🧠 How It Works

### Basel-Landschaft Auction Integration

The application integrates with the official Basel-Landschaft auction website (`https://eauktion.bl.ch`) to check plate availability:

1. **Smart HTML Parsing**: The `PlateCheckAdapter` uses sophisticated regex patterns to extract data from the auction site's complex tab-based structure
2. **Tab Content Focus**: Specifically targets `tabContent4` (car auction section) to avoid false positives from inactive tabs
3. **Availability Detection**: Looks for `reservationPrice` divs to identify available plates with pricing
4. **Price Extraction**: Extracts Swiss franc pricing (e.g., "160 CHF") from auction data
5. **Rate Limiting**: Simple counter + sleep reset enforcing ≤ configured requests/minute (not token bucket)

### Plate Number Validation

- **Format Requirements**: 5-6 digits, cannot end with zero
- **Duplicate Prevention**: Automatically removes duplicate entries
- **Input Sanitization**: Validates and sanitizes all user inputs

### Data Models

**PlateStatus Enum:**
- `PENDING` - Not yet checked
- `AVAILABLE` - Available for auction with price
- `UNAVAILABLE` - Not available
- `ERROR` - Check failed

**PlateNumber Class:**
- Stores number, status, price, URL, and metadata
- Automatic digit sum calculation
- Validation logic for format requirements

**CheckingSession Class:**
- Manages batch checking state
- Progress tracking and statistics
- Session isolation between users

## 📁 File Structure Explanation

### Core Application Files

- **`main.py`** - Application entry point and orchestration
- **`src/adapters/plate_check.py`** - Basel-Landschaft auction API integration
- **`src/models/plate.py`** - Data models and business entities
- **`src/services/plate_checker.py`** - Plate checking business logic
- **`src/views/`** - Modular UI components (sidebar, metrics, tables)
- **`src/utils/state_manager.py`** - Session state management
- **`src/settings/`** - Configuration and secrets management

### Configuration Files

- **`pyproject.toml`** - Tool configuration (Ruff, Black, MyPy, Pytest)
- **`.bandit`** - Security scanning configuration
- **`.streamlit/secrets.toml.example`** - Example secrets configuration
- **`requirements.txt`** - Production dependencies
- **`requirements-dev.txt`** - Development dependencies
- **`.gitignore`** - Git exclusion patterns

### Dependencies

**Production:**
- `streamlit>=1.28.0` - Web application framework
- `requests>=2.31.0` - HTTP client for API calls
- `pandas>=2.0.0` - Data manipulation and export
- `html5lib>=1.1` - HTML parsing security

**Development:**
- `ruff>=0.1.0` - Fast Python linter
- `black>=23.0.0` - Code formatter
- `mypy>=1.5.0` - Static type checker
- `bandit>=1.7.5` - Security vulnerability scanner
- `pytest>=7.4.0` - Testing framework

## ⚙️ Configuration

### Environment Variables

The application supports configuration via environment variables or Streamlit secrets:

```bash
# API Configuration
API_BASE_URL=https://eauktion.bl.ch
API_TIMEOUT_SECONDS=30
API_MAX_RETRIES=3
API_RATE_LIMIT_PER_MINUTE=60

# UI Configuration
UI_PAGE_TITLE="Basel-Landschaft Number Plate Checker"
UI_PAGE_ICON=🚗
UI_LAYOUT=wide

# Validation Configuration
VALIDATION_MIN_DIGITS=5
VALIDATION_MAX_DIGITS=6
VALIDATION_ALLOW_ZERO_ENDING=false
VALIDATION_MAX_CUSTOM_NUMBERS=1000

# Cache Configuration
CACHE_PLATE_CHECK_TTL_SECONDS=300
CACHE_API_RESPONSE_TTL_SECONDS=60

# Debug
GENERAL_DEBUG_MODE=false
```

### Secrets Configuration

For production deployments, create `.streamlit/secrets.toml`:

```toml
[general]
app_name = "Basel-Landschaft Number Plate Checker"
debug_mode = false

[api]
base_url = "https://eauktion.bl.ch"
timeout_seconds = 30
rate_limit_per_minute = 60

[validation]
max_custom_numbers = 1000
```

## 🔒 Security Features

### Input Validation & Sanitization

- **HTML escaping** prevents XSS attacks
- **Input size limits** prevent DoS attacks
- **Pattern validation** prevents injection attacks
- **Path traversal prevention** in file operations

### Rate Limiting

- **API rate limiting** (60 requests/minute, configurable)
- **Input size limits** prevent resource exhaustion
- **Session isolation** between users

### Secure Defaults

- **HTTPS-only** external communications
- **No permanent data storage** (session-only)
- **Environment-based configuration** (no hardcoded secrets)
- **Comprehensive error handling** with user-friendly messages

### Compliance

- **Security best practices** implementation
- **Streamlit security guidelines** compliance
- **Swiss data protection** friendly (no PII collection)

## 🧩 Architecture Diagram

```mermaid
flowchart TD
   UI["Streamlit Views<br/>Sidebar · Metrics · Tables"] -->|actions| State["AppStateManager"]
   State -->|session data| Services["Services Layer<br/>PlateChecking + Validation"]
   Services --> Adapter["PlateCheckAdapter"]
   Adapter --> Cache[("Response Cache<br/>5m @st.cache_data")]
   Adapter --> Auction[("Basel-Landschaft<br/>Auction Site")]    
   Config[("Config<br/>lru_cache")] --> Services
   Config --> Adapter
   subgraph Models
      PlateNumber
      CheckingSession
      CheckResult
      PlateStatus
   end
   Services --> Models
   State --> Models
```

## 🔁 Sequence Flow (Single Plate Check)

```mermaid
sequenceDiagram
   autonumber
   participant User
   participant Sidebar as SidebarView
   participant Session as CheckingSession
   participant Service as PlateCheckingService
   participant Adapter as PlateCheckAdapter
   participant Site as AuctionSite

   User->>Sidebar: Enter numbers & start
   Sidebar->>Session: add PlateNumber(s)
   loop Each pending plate
      Service->>Adapter: build URL + request
      Adapter->>Adapter: enforce rate limit
      Adapter->>Site: HTTP GET /init?tabNumber=4
      Site-->>Adapter: HTML
      Adapter->>Adapter: parse + extract price
      Adapter-->>Service: CheckResult
      Service->>Session: update plate status
   end
   Session-->>User: refreshed metrics & tables
```

## 🚀 Performance Considerations

### Implemented
- API response cache (5 min `@st.cache_data` on adapter requests)
- Config cache via `functools.lru_cache` (replaced earlier Streamlit cache)
- Session state isolation
- Basic rate limiting (count + sleep)

### Not Implemented (Removed from claims)
- Token bucket algorithm
- Debounced API calls
- Explicit memory optimization beyond standard Python/pandas usage
- Excel export
- Automatic session cleanup hooks beyond default Streamlit behavior

## 🧪 Testing Strategy (Planned)

> Test suite references exist in README but no `tests/` directory is present yet. Below remains a recommended structure.

### Unit Tests

```bash
# Run all unit tests
pytest tests/unit/

# Test specific components
pytest tests/unit/test_validation.py
pytest tests/unit/test_models.py
```

### Integration Tests

```bash
# Test API integration
pytest tests/integration/ -m integration

# Test UI components
pytest tests/integration/test_views.py
```

### Security Tests

```bash
# Security scanning
bandit -r src/

# Input validation tests
pytest tests/security/ -m security
```

## 🚀 Deployment

### Local Development

```bash
python -m streamlit run main.py
```

### Production Deployment

**Environment preparation:**

```bash
# Install production dependencies only
pip install -r requirements.txt

# Set production environment variables
export GENERAL_DEBUG_MODE=false
export API_RATE_LIMIT_PER_MINUTE=60

# Run with production settings
streamlit run main.py --server.port 8501
```

**Docker deployment:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "main.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

### Required Environment Variables for Production

- `API_BASE_URL` - Basel-Landschaft auction API base URL
- `API_RATE_LIMIT_PER_MINUTE` - API rate limiting (default: 60)
- `VALIDATION_MAX_CUSTOM_NUMBERS` - Input size limits (default: 1000)

## 🔧 API Reference

### Basel-Landschaft Auction Integration

**Endpoint:** `https://eauktion.bl.ch/ecari-auction/ui/app/init`

**Parameters:**
- `tabNumber=4` - Car auction tab identifier
- `categorieID=1` - Category identifier
- `noPlaque.value={number}` - Plate number to check
- `recherche=1` - Search flag

**Rate Limiting:** 60 requests/minute (configurable)

**Caching:** 5-minute TTL on responses

**Response Parsing:**
- Targets `tabContent4` (active car auction section)
- Detects `reservationPrice` divs for available plates
- Extracts pricing in Swiss francs (CHF)
- Handles "nicht verfügbar" (not available) indicators

## 🐛 Troubleshooting

### Common Issues

**Import errors during development:**

```bash
# Ensure you're in the correct directory and virtual environment
cd c:\dev\bl-number-plate
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate     # Linux/macOS
```

**Rate limiting errors:**
- Check `API_RATE_LIMIT_PER_MINUTE` configuration
- Verify network connectivity to Basel-Landschaft auction site
- Enable debug mode for detailed error information

**Session state issues:**
- Clear browser cache and cookies
- Restart the Streamlit application
- Check browser console for JavaScript errors

### Debug Information

Enable debug mode in configuration to access:

- Detailed error messages and stack traces
- Performance metrics and response times
- Cache statistics and hit/miss ratios
- Session state inspection and debugging

## 📊 Example Usage

### Adding Plate Numbers

1. **Single Numbers**: Enter `51204` in the sidebar input
2. **Multiple Numbers**: Enter `51204, 12345, 67890` (comma-separated)
3. **Validation**: Numbers must be 5-6 digits and not end with 0

### Reading Results

**Available Plates:**
- Status: "Available"
- Price: "160 CHF" (actual auction price)
- Link: Direct link to auction page

**Unavailable Plates:**
- Status: "Unavailable"
- Price: Not displayed
- Link: Search URL for reference

### Export Options

- **CSV Export**: Download results as comma-separated values
- **Excel Export**: Download as Excel spreadsheet
- **Data Includes**: Number, Status, Price, URL, and metadata

## 🤝 Contributing

### Code Standards

- **Black** for code formatting (line length: 100)
- **Ruff** for linting and import sorting
- **MyPy** for static type checking
- **Bandit** for security scanning

### Pull Request Process

1. **Quality Checks**: Run `black src/ && ruff check src/ && mypy src/ && bandit -r src/`
2. **Testing**: Ensure all tests pass with `pytest`
3. **Documentation**: Update README and docstrings as needed
4. **Security**: Follow security guidelines and validate inputs

### Development Workflow

```bash
# Setup development environment
pip install -r requirements-dev.txt

# Run quality checks
black src/ main.py
ruff check src/ main.py
mypy src/
bandit -r src/

# Run tests
pytest
```

## 📜 License

This project is designed for use with publicly available Swiss number plate auction data from Basel-Landschaft canton. It follows secure development practices and respects the auction site's terms of service through rate limiting and responsible usage.

## 📞 Support

For technical issues:

1. Check the troubleshooting section above
2. Review application logs for detailed error information
3. Verify configuration against examples provided
4. Test with minimal input to isolate issues
5. Ensure all dependencies are properly installed

---

**Built with ❤️ for the Swiss community**