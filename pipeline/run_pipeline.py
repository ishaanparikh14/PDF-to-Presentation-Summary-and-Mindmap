"""Orchestrate slide rendering, summary, and mindmap generation.

Running this script will:
- Generate the academic summary and mind map JSON/Markdown (insights/generate_insights.py)
- Render the mind map PNG (insights/mindmap/render_mindmap.py)
- Render the HTML slide deck (slide_renderer/render_slides.py)
- Copy all resulting artifacts into the top-level outputs/ folder
"""

from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent
OUTPUT_ROOT = ROOT / "outputs"

# Tasks to execute (label, script path, extra args)
TASKS = [
	("Summary and mind map generation", ROOT / "insights" / "generate_insights.py", []),
	("Mind map PNG render", ROOT / "insights" / "mindmap" / "render_mindmap.py", []),
	("Slide deck render", ROOT / "slide_renderer" / "render_slides.py", []),
]

# Artifacts to collect (source, destination under outputs/)
ARTIFACTS = [
	(ROOT / "insights" / "summary" / "summary.txt", OUTPUT_ROOT / "summary" / "summary.txt"),
	(ROOT / "insights" / "mindmap" / "mindmap.json", OUTPUT_ROOT / "mindmap" / "mindmap.json"),
	(ROOT / "insights" / "mindmap" / "mindmap.md", OUTPUT_ROOT / "mindmap" / "mindmap.md"),
	(ROOT / "insights" / "mindmap" / "mindmap.png", OUTPUT_ROOT / "mindmap" / "mindmap.png"),
	(ROOT / "slide_renderer" / "deck.html", OUTPUT_ROOT / "slides" / "deck.html"),
]

ASSETS_SRC = ROOT / "slide_renderer" / "assets"
ASSETS_DST = OUTPUT_ROOT / "slides" / "assets"


def run_task(label: str, script: Path, extra_args: list[str]) -> None:
	"""Run a Python script using the current interpreter."""
	cmd = [sys.executable, str(script), *extra_args]
	print(f"\n==> {label}")
	subprocess.run(cmd, check=True)


def copy_artifacts() -> list[Path]:
	"""Copy generated artifacts into outputs/ (preserves simple subfolders)."""
	copied: list[Path] = []
	for src, dst in ARTIFACTS:
		if not src.exists():
			print(f"[WARN] Missing artifact (skipped): {src.relative_to(ROOT)}")
			continue

		dst.parent.mkdir(parents=True, exist_ok=True)
		shutil.copy(src, dst)
		copied.append(dst)

	if ASSETS_SRC.exists():
		# Copy slide assets (images) so deck.html can resolve local references if needed.
		shutil.copytree(ASSETS_SRC, ASSETS_DST, dirs_exist_ok=True)
		copied.append(ASSETS_DST)

	return copied


def main() -> None:
	OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

	for label, script, args in TASKS:
		run_task(label, script, args)

	copied = copy_artifacts()

	print("\nArtifacts available under outputs/:")
	for path in copied:
		print(f" - {path.relative_to(ROOT)}")


if __name__ == "__main__":
	try:
		main()
	except subprocess.CalledProcessError as exc:
		print(f"[ERROR] Step failed: {exc}")
		sys.exit(exc.returncode if exc.returncode is not None else 1)
