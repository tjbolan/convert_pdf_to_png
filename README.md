# PDF to PNG Converter

A lightweight command-line tool for batch converting PDF documents into high-quality PNG images. Automatically finds all PDF files in your directory tree and creates PNG folders next to each PDF. Designed for developers and technical users who need rapid, automated PDF-to-image conversion without GUI overhead.

## Features

- 🚀 **Batch Processing**: Convert multiple PDFs in a single execution
- 📁 **Smart Discovery**: Recursively finds all PDF files in directory tree
- 📍 **Local Output**: Creates PNG folders next to each PDF file
- 🎨 **Resolution Control**: Adjustable output quality for various use cases
- 📊 **Progress Tracking**: Real-time conversion progress and summary statistics
- 🔧 **Zero Configuration**: Works immediately with any directory structure
- ⚡ **Fast Performance**: Uses PyMuPDF for optimal conversion speed
- 🏷️ **Flexible Output**: Customizable output directory naming with prefix options

## Requirements

- Python 3.12+ (dev pinned to 3.13; see `.python-version`)
- PyMuPDF library (installed automatically with UV)

## Installation

### Using UV (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/pdf-to-png-converter.git
cd pdf-to-png-converter

# Install UV if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv venv
uv sync

# Run the converter
uv run python main.py
```

### Using pip

```bash
# Clone the repository
git clone https://github.com/yourusername/pdf-to-png-converter.git
cd pdf-to-png-converter

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install PyMuPDF

# Run the converter
python main.py
```

## Usage

### Command Line Options

```
usage: main.py [-h] [-r RESOLUTION] [-o OUTPUT] [-v]

PDF to PNG Converter - Batch convert PDF documents to PNG images

options:
  -h, --help            show this help message and exit
  -r RESOLUTION, --resolution RESOLUTION
                        Resolution factor (default: 1.0, which is 72 DPI).
                        Use 2.0 for double resolution (144 DPI), 0.5 for half (36 DPI)
  -o OUTPUT, --output OUTPUT
                        Output directory prefix in form <output>_png
                        (default: <pdf_name>_png - strips _pdf suffix if present in pdf_name)
  -v, --verbose         Enable verbose output with detailed progress

```

### How It Works

The tool recursively scans for PDF files in the directory tree from which the program is called:

```
your_directory/
├── document.pdf              # PDF at root level
├── documents/
│   ├── report.pdf           # PDF in subdirectory
│   └── nested/
│       └── manual.pdf       # PDF in nested subdirectory
└── presentations/
    └── slides.pdf           # Another PDF
```

Each PDF gets its own PNG folder created in the same directory:

```
your_directory/
├── document.pdf
├── document_png/            # Created next to document.pdf
├── documents/
│   ├── report.pdf
│   ├── report_png/         # Created next to report.pdf
│   └── nested/
│       ├── manual.pdf
│       └── manual_png/     # Created next to manual.pdf
└── presentations/
    ├── slides.pdf
    └── slides_png/         # Created next to slides.pdf
```

### Basic Usage

```bash
# Convert all PDFs in current directory (default resolution)
uv run python main.py

# Or if using pip installation
python main.py
```

### Advanced Options

```bash
# High-resolution conversion (2x default, ~144 DPI)
uv run python main.py --resolution 2.0

# Low-resolution for thumbnails (0.5x default, ~36 DPI)
uv run python main.py -r 0.5

# Verbose mode with detailed progress
uv run python main.py -v

# Custom output prefix (creates output_png folder for all conversions)
uv run python main.py --output output

# Show help
uv run python main.py --help
```

### Output Structure

Each PDF file gets its own PNG folder with organized page files:

```
parent_directory/
├── document.pdf
└── document_png/                 # Created next to the PDF
    ├── 01_document_pg_01.png    # For PDFs with < 100 pages
    ├── 02_document_pg_02.png
    └── 03_document_pg_03.png
```

For PDFs with 100+ pages:
```
parent_directory/
├── large_document.pdf
└── large_document_png/
    ├── 001_large_document_pg_001.png  # 3-digit padding
    ├── 002_large_document_pg_002.png
    └── 150_large_document_pg_150.png
```

With custom output prefix:

```bash
# Creates output_png/ folders next to each PDF with the same prefix
uv run python main.py --output output

Result:
parent_directory/
├── document.pdf
├── output_png/                   # Uses custom prefix, contains pages from document.pdf
└── subdirectory/
    ├── report.pdf
    └── output_png/               # Same prefix, contains pages from report.pdf
```

**Note:** When using `--output`, each PDF gets its own `<prefix>_png` folder in its respective directory. The pages from different PDFs in the same directory will be combined in the same output folder.

## Resolution Guide

The resolution parameter controls output quality:

| Resolution | DPI  | Use Case                        | File Size |
|------------|------|--------------------------------|-----------|
| 0.5        | 36   | Thumbnails, previews           | Small     |
| 1.0        | 72   | Screen display (default)       | Medium    |
| 1.5        | 108  | High-quality screen display    | Large     |
| 2.0        | 144  | Print-ready, detailed viewing  | Very Large|
| 3.0        | 216  | Professional printing          | Huge      |

## Error Handling

The tool handles various error conditions gracefully:

| Situation | Behavior |
|-----------|----------|
| Corrupted PDF | Error logged, continues with next PDF |
| Permission denied | Error displayed, file skipped |
| No PDFs found | Helpful message explaining usage |
| Existing PNG folder | Overwrites existing PNG files |

## Performance

- **Speed**: Approximately 300ms per page at default resolution
- **Memory**: Processes pages individually to minimize memory usage
- **Scalability**: Tested with PDFs up to 1000 pages

### Benchmark Results

| Document Size | Resolution | Time      | Output Size |
|--------------|------------|-----------|-------------|
| 10 pages     | 1.0        | ~3 sec    | ~5 MB       |
| 100 pages    | 1.0        | ~30 sec   | ~50 MB      |
| 100 pages    | 2.0        | ~60 sec   | ~200 MB     |

## Development

### Project Structure

```
pdf-to-png-converter/
├── main.py           # CLI entry point and orchestration
├── helpers.py        # Pure functions for PDF processing
├── README.md         # This file
├── pyproject.toml    # Project configuration and dependencies
└── tests/            # Test suite
```

### Running Tests

```bash
# Run all tests
uv run pytest tests/ -v

# Run with coverage
uv run pytest tests/ --cov=. --cov-report=term-missing
```

### Code Quality

```bash
# Format code
uv run ruff format .

# Lint code
uv run ruff check .

# Type checking
uv run mypy main.py helpers.py
```

## Troubleshooting

### Common Issues

**Issue**: "No module named 'fitz'"
- **Solution**: Install PyMuPDF: `uv add PyMuPDF` or `pip install PyMuPDF`

**Issue**: "Permission denied" error
- **Solution**: Check file permissions or run from a directory with write access

**Issue**: PDF not converting
- **Solution**: Ensure PDF is not corrupted and has .pdf extension

**Issue**: Output images are blurry
- **Solution**: Increase resolution parameter: `--resolution 2.0` or higher

### Debug Mode

For detailed debugging information:

```bash
# Enable verbose output
uv run python main.py -v

# Check Python and dependency versions
uv run python -c "import sys; import fitz; print(f'Python: {sys.version}\nPyMuPDF: {fitz.version[0]}')"
```

## License

MIT License - See LICENSE file for details

## Acknowledgments

- Built with [PyMuPDF](https://pymupdf.readthedocs.io/) for fast PDF processing
