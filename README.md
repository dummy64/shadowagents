# Shadow Agents — CSV Agent

A CLI tool that updates CSV files using natural language instructions, powered by OpenAI GPT.

## How it works

1. You provide a CSV file and a plain English instruction
2. The agent sends the file schema + instruction to GPT-4o-mini
3. GPT generates a pandas operation to fulfill the instruction
4. The agent executes it and saves the updated CSV

## Setup

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-key-here"
```

## Usage

```bash
# Modify CSV in place
python3 agent.py data.csv "set status to done for row 3"

# Preview changes before applying
python3 agent.py data.csv "increase all prices by 10%" --preview
```

### Examples

```bash
python3 agent.py test.csv "add a column called priority with value low"
python3 agent.py test.csv "delete all rows where status is inactive"
python3 agent.py test.csv "sort by age descending"
python3 agent.py test.csv "set status to inactive for Bob" --preview
```

## Options

| Argument | Description |
|---|---|
| `file` | Path to the CSV file |
| `instruction` | Natural language instruction |
| `--preview` | Show a diff and ask for confirmation before saving |
