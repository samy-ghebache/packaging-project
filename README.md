# TP Packaging NG20

A Python package for working with the 20 Newsgroups dataset and LDA (Latent Dirichlet Allocation) topic modeling.

## Features

This package provides four command-line tools:

1. **fetch-ng20**: Download documents from the 20 Newsgroups dataset
2. **train-lda**: Train an LDA topic model on text documents
3. **describe-doc**: Describe a document using a trained LDA model
4. **count-lines**: Count the number of lines in a file

## Installation

### From source

Clone the repository and install the package:

```bash
# Clone the repository (or navigate to the project directory)
cd tp_packaging

# Install the package in editable mode (for development)
pip install -e .

# Or install normally
pip install .

# To install with development dependencies
pip install -e ".[dev]"
```

### Using pip with requirements.txt

```bash
pip install -r requirements.txt
```

## Usage

### 1. fetch-ng20: Fetch documents from 20 Newsgroups

Download N documents from a specific category and save them to a directory.

```bash
fetch-ng20 <category> <n_documents> <output_dir>
```

**Example:**
```bash
# Fetch 10 documents from the sci.space category and save to ./data
fetch-ng20 sci.space 10 ./data
```

This will create a directory structure: `./data/sci.space/` containing files `0.txt`, `1.txt`, ..., `9.txt`

**Available categories:**
- `alt.atheism`
- `comp.graphics`
- `comp.os.ms-windows.misc`
- `comp.sys.ibm.pc.hardware`
- `comp.sys.mac.hardware`
- `comp.windows.x`
- `misc.forsale`
- `rec.autos`
- `rec.motorcycles`
- `rec.sport.baseball`
- `rec.sport.hockey`
- `sci.crypt`
- `sci.electronics`
- `sci.med`
- `sci.space`
- `soc.religion.christian`
- `talk.politics.guns`
- `talk.politics.mideast`
- `talk.politics.misc`
- `talk.religion.misc`

### 2. train-lda: Train an LDA topic model

Train an LDA model on text files and save it as a pickle file.

```bash
train-lda <input_dir> <output_model> [--n-topics N] [--max-features M]
```

**Example:**
```bash
# Train a model with 10 topics on documents in ./data
train-lda ./data ./models/lda_model.pkl --n-topics 10 --max-features 1000
```

**Options:**
- `--n-topics`: Number of topics to discover (default: 10)
- `--max-features`: Maximum number of features for the vectorizer (default: 1000)

### 3. describe-doc: Describe a document using a trained model

Analyze a document and display its top topics with the most important words.

```bash
describe-doc <document_path> <model_path> [--n-topics N] [--n-words W]
```

**Example:**
```bash
# Describe a document showing top 3 topics with 5 words each
describe-doc ./data/sci.space/0.txt ./models/lda_model.pkl --n-topics 3 --n-words 5
```

**Output example:**
```
Document description:

Topic 1 (weight: 0.4532): space, nasa, orbit, launch, mission
Topic 2 (weight: 0.3210): satellite, earth, planet, astronomy, telescope
Topic 3 (weight: 0.1543): research, science, data, study, analysis
```

**Options:**
- `--n-topics`: Number of top topics to display (default: 3)
- `--n-words`: Number of top words per topic (default: 5)

### 4. count-lines: Count lines in a file

Count and display the number of lines in a file.

```bash
count-lines <file_path>
```

**Example:**
```bash
# Count lines in a file
count-lines ./data/sci.space/0.txt
```

**Output:**
```
42
```

## Complete Workflow Example

Here's a complete example workflow from fetching data to analyzing documents:

```bash
# 1. Fetch 50 documents from two different categories
fetch-ng20 sci.space 50 ./data
fetch-ng20 rec.sport.baseball 50 ./data

# 2. Train an LDA model on all documents
train-lda ./data ./models/model.pkl --n-topics 5 --max-features 500

# 3. Describe a document from the dataset
describe-doc ./data/sci.space/0.txt ./models/model.pkl

# 4. Count lines in a document
count-lines ./data/sci.space/0.txt
```

## Development

### Running tests

```bash
# Run doctests for the line_counter module
python -m doctest src/tp_packaging_ng20/line_counter.py -v

# Or run the module directly (it will run doctests)
python src/tp_packaging_ng20/line_counter.py
```

### Building documentation

```bash
# Install with development dependencies first
pip install -e ".[dev]"

# Navigate to docs directory and build
cd docs
make html

# View the documentation
open _build/html/index.html  # On macOS
# or
xdg-open _build/html/index.html  # On Linux
```

## Package Structure

```
tp_packaging/
├── pyproject.toml          # Project metadata and build configuration
├── setup.cfg               # Additional setuptools configuration
├── requirements.txt        # Package dependencies
├── README.md              # This file
├── docs/                  # Sphinx documentation
└── src/
    └── tp_packaging_ng20/
        ├── __init__.py            # Package initialization
        ├── fetch_ng20.py          # Fetch documents module
        ├── line_counter.py        # Line counting module
        └── lda_utils/             # LDA utilities subpackage
            ├── __init__.py
            ├── trainer.py         # LDA model training
            └── describer.py       # Document description
```

## Dependencies

- **Python**: >=3.8
- **scikit-learn**: >=1.0.0 (for LDA and text processing)
- **numpy**: >=1.20.0 (required by scikit-learn)

### Optional development dependencies

- **pytest**: >=7.0.0 (for testing)
- **sphinx**: >=4.0.0 (for documentation)
- **sphinx-rtd-theme**: >=1.0.0 (for documentation theme)

## Logging

All modules use Python's built-in `logging` module to log important operations and errors. Logs are output to stderr with the following format:

```
2024-01-15 10:30:45,123 - tp_packaging_ng20.fetch_ng20 - INFO - Fetching documents from category: sci.space
```

## Documentation

All functions are documented using Google-style docstrings. The documentation includes:

- Function description
- Arguments with types
- Return values with types
- Raised exceptions
- Usage examples

View the full API documentation by building the Sphinx docs (see Development section above).

## License

MIT License

## Author

TP Student (student@example.com)

## Contributing

This is a teaching project (TP - Travaux Pratiques). Contributions should follow Python best practices:

- Use Google-style docstrings
- Include type hints
- Write doctests for testable functions
- Follow PEP 8 style guidelines
- Use logging for operations tracking
