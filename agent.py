import argparse, os, sys, re
import pandas as pd
from openai import OpenAI

SYSTEM_PROMPT = """You are a data assistant. Given a pandas DataFrame schema and a user instruction,
return ONLY a Python code block that modifies the DataFrame variable `df` in place using pandas.
Do not import anything. Do not print anything. Do not reassign `df` — mutate it directly.
Wrap your code in ```python ... ``` markers."""


def load_csv(path):
    if not os.path.exists(path):
        sys.exit(f"Error: file not found: {path}")
    try:
        df = pd.read_csv(path)
    except Exception as e:
        sys.exit(f"Error reading CSV: {e}")
    if df.empty:
        sys.exit("Error: CSV file is empty")
    return df


def build_prompt(df, instruction):
    sample = df.head(3).to_string(index=True)
    return (
        f"Columns and dtypes:\n{df.dtypes.to_string()}\n\n"
        f"Sample rows:\n{sample}\n\n"
        f"Total rows: {len(df)}\n\n"
        f"Instruction: {instruction}"
    )


def call_gpt(user_prompt):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit("Error: OPENAI_API_KEY environment variable is not set")
    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0,
    )
    return resp.choices[0].message.content


def extract_code(response):
    m = re.search(r"```(?:python)?\s*\n(.*?)```", response, re.DOTALL)
    if not m:
        sys.exit(f"Error: could not extract code from GPT response:\n{response}")
    return m.group(1).strip()


def execute_code(df, code):
    scope = {"df": df, "pd": pd}
    try:
        exec(code, {"__builtins__": {}}, scope)
    except Exception as e:
        sys.exit(f"Error executing generated code: {e}\n\nCode was:\n{code}")
    return scope["df"]


def show_diff(original, modified):
    changes = []
    # new or removed columns
    new_cols = set(modified.columns) - set(original.columns)
    removed_cols = set(original.columns) - set(modified.columns)
    if new_cols:
        changes.append(f"  Added columns: {', '.join(new_cols)}")
    if removed_cols:
        changes.append(f"  Removed columns: {', '.join(removed_cols)}")
    # row count change
    if len(modified) != len(original):
        changes.append(f"  Row count: {len(original)} -> {len(modified)}")
    # cell-level changes on shared columns/rows
    shared_cols = list(set(original.columns) & set(modified.columns))
    max_rows = min(len(original), len(modified))
    for col in shared_cols:
        for i in range(max_rows):
            o, n = str(original[col].iloc[i]), str(modified[col].iloc[i])
            if o != n:
                changes.append(f"  [{i}, {col}]: {o} -> {n}")
    if not changes:
        print("No changes detected.")
        return False
    print("Changes:")
    for c in changes:
        print(c)
    return True


def main():
    parser = argparse.ArgumentParser(description="CSV Agent — update CSV files with natural language")
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument("instruction", help="Natural language instruction for updating the data")
    parser.add_argument("--preview", action="store_true", help="Show changes and ask for confirmation before saving")
    args = parser.parse_args()

    df = load_csv(args.file)
    print(f"Loaded {args.file}: {df.shape[0]} rows, {df.shape[1]} columns")

    prompt = build_prompt(df, args.instruction)
    print("Calling GPT...")
    response = call_gpt(prompt)
    code = extract_code(response)
    print(f"Generated code:\n{code}\n")

    original = df.copy()
    df = execute_code(df, code)

    if args.preview:
        has_changes = show_diff(original, df)
        if has_changes:
            confirm = input("Apply changes? [y/n]: ").strip().lower()
            if confirm != "y":
                print("Aborted.")
                return
    df.to_csv(args.file, index=False)
    print(f"Saved to {args.file}")


if __name__ == "__main__":
    main()
