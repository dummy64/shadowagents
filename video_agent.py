import argparse, os, sys, base64, tempfile, shutil
import cv2
from openai import OpenAI

MAX_FRAMES = 20

SYSTEM_PROMPT = """You are a UI action analyst. You will receive a sequence of screenshots from a screen recording.
Analyze the frames in order and produce a numbered list of the UI actions the user performed.
Be specific: mention what was clicked, typed, selected, scrolled, or navigated to.
Output ONLY the numbered list, nothing else."""


def extract_frames(video_path, interval):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        sys.exit(f"Error: cannot open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    frame_step = max(1, int(fps * interval))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    tmpdir = tempfile.mkdtemp()
    frames = []
    idx = 0
    while idx < total and len(frames) < MAX_FRAMES:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            break
        path = os.path.join(tmpdir, f"frame_{len(frames):03d}.jpg")
        cv2.imwrite(path, frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        frames.append(path)
        idx += frame_step
    cap.release()
    if not frames:
        shutil.rmtree(tmpdir)
        sys.exit("Error: no frames could be extracted from the video")
    return tmpdir, frames


def encode_frame(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def call_gpt(frames):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit("Error: OPENAI_API_KEY environment variable is not set")
    content = [{"type": "text", "text": f"Here are {len(frames)} sequential screenshots from a screen recording. List the UI actions performed:"}]
    for path in frames:
        content.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{encode_frame(path)}", "detail": "low"}})
    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
        temperature=0,
    )
    return resp.choices[0].message.content


def main():
    parser = argparse.ArgumentParser(description="Video Watcher — extract UI action steps from screen recordings")
    parser.add_argument("video", help="Path to the video file (MP4, MOV, etc.)")
    parser.add_argument("--interval", type=float, default=2.0, help="Seconds between frame samples (default: 2)")
    args = parser.parse_args()

    if not os.path.exists(args.video):
        sys.exit(f"Error: file not found: {args.video}")

    print(f"Extracting frames from {args.video} (every {args.interval}s, max {MAX_FRAMES} frames)...")
    tmpdir, frames = extract_frames(args.video, args.interval)
    print(f"Extracted {len(frames)} frames. Sending to GPT-4o vision...")

    try:
        result = call_gpt(frames)
        print(f"\nActions detected:\n{result}")
    finally:
        shutil.rmtree(tmpdir)


if __name__ == "__main__":
    main()
