# Shadow Agents

A collection of lightweight AI agents powered by OpenAI GPT.

## Agents

### 1. CSV Agent — Natural language CSV updates

Update CSV files using plain English instructions.

**How it works:**
1. You provide a CSV file and a plain English instruction
2. The agent sends the file schema + instruction to GPT-4o-mini
3. GPT generates a pandas operation to fulfill the instruction
4. The agent executes it and saves the updated CSV

**Usage:**
```bash
python3 agent.py data.csv "set status to done for row 3"
python3 agent.py data.csv "increase all prices by 10%" --preview
python3 agent.py test.csv "add a column called priority with value low"
python3 agent.py test.csv "delete all rows where status is inactive"
python3 agent.py test.csv "sort by age descending"
```

| Argument | Description |
|---|---|
| `file` | Path to the CSV file |
| `instruction` | Natural language instruction |
| `--preview` | Show a diff and ask for confirmation before saving |

---

### 2. Video Watcher — Extract UI actions from screen recordings

Record your screen, feed the video to the agent, and get a numbered list of every UI action you performed.

**How it works:**
1. You provide a screen recording (MP4, MOV, etc.)
2. The agent extracts frames at regular intervals using OpenCV
3. Frames are sent to GPT-4o vision for analysis
4. GPT returns a numbered list of UI actions observed

**Usage:**
```bash
python3 video_agent.py recording.mp4
python3 video_agent.py demo.mov --interval 1
python3 video_agent.py walkthrough.mp4 --interval 3
```

| Argument | Description |
|---|---|
| `video` | Path to the video file (MP4, MOV, etc.) |
| `--interval` | Seconds between frame samples (default: 2) |

---

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="your-key-here"
```
