# Clean Code Bot

Automated code refactorer that applies SOLID principles and adds comprehensive documentation using LLM.

## Features

- **Chain of Thought (CoT) Prompting**: Analyzes code logically before refactoring
- **Prompt Injection Defense**: Input validation and sanitization
- **LLM Providers**: Supports OpenAI and Groq (free tier)
- **Clean Architecture**: Modular design with separation of concerns

## Project Structure

```
clean-code-bot-homework/
├── main.py                      # CLI entry point
├── requirements.txt             # Dependencies
├── .env.example                 # Environment template
├── clean_code_bot/
│   ├── __init__.py
│   ├── config.py                # Configuration management
│   ├── cli.py                   # Argument parsing
│   ├── engine.py                # Main pipeline
│   ├── prompts.py               # CoT prompt templates
│   ├── providers.py             # LLM abstraction
│   └── sanitize.py              # Security module
└── examples/
    ├── dirty_user_auth.py       # Before: User auth (dirty)
    ├── clean_user_auth.py       # After: User auth (clean)
    ├── dirty_data_processor.py   # Before: Data processor (dirty)
    └── clean_data_processor.py  # After: Data processor (clean)
```

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Configure API key (Groq recommended - free)
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

Get your API key:
- [Groq](https://console.groq.com) (free, fast)
- [OpenAI](https://platform.openai.com/api-keys) (pay-as-you-go)

## Usage

```bash
# Refactor a file
python main.py examples/dirty_user_auth.py

# Custom output path
python main.py examples/dirty_user_auth.py -o clean_auth.py

# Use OpenAI provider
python main.py examples/dirty_user_auth.py -p openai

# Read from stdin
cat examples/dirty_user_auth.py | python main.py --stdin

# Verbose output
python main.py examples/dirty_user_auth.py -v
```

## Summary
1. Takes a dirty Python file (messy, undocumented code)
2. Sends it to Groq/OpenAI LLM
3. Receives a clean version (SOLID principles, docstrings, type hints)
4. Saves it as clean_<**filename**>.py

## How It Works

1. **Input Validation**: Checks Python syntax and scans for injection patterns
2. **Sanitization**: Removes suspicious content and dangerous imports
3. **CoT Prompting**: Systematically analyzes SOLID violations before refactoring
4. **LLM Processing**: Generates clean, documented code
5. **Output**: Writes refactored code with docstrings and type hints

## Security

- All user input is treated as untrusted data
- Prompt injection patterns are detected and redacted
- Dangerous imports (os, sys) are flagged
- Input size is limited to prevent DoS attacks

## Component Diagram
![Component Diagram](assets/img/component-diagram.png)

## Data Flow Diagram
![Data Flow Diagram](assets/img/data-flow-driagram.png)

![Data Flow Diagram](assets/img/deployment-diagram.png)
