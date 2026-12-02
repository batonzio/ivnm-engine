"""Export verified preview tracks and their HyperDeko bindings."""
import argparse
import html
import json
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from pipeline import ff, file_under, read, sha


def export(source, target):
    manifest = read(source / "manifest.json")
    report_path = source / "qa-report.json"
    if (manifest["status"] != "technical_pass_pending_listening"
            or manifest["qa_sha256"] != sha(report_path)):
        raise ValueError("A complete technical QA report is required")
    report = {track["id"]: track for track in read(report_path)["tracks"]}
    tracks = manifest["tracks"]
    bindings = {(track["lesson"], track["slide"]) for track in tracks}
    if not tracks or len(bindings) != len(tracks):
        raise ValueError("Expected distinct lesson and slide bindings")

    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        scratch = Path(temp)
        result = scratch / "preview.zip"
        sections = []
        with ZipFile(result, "w", ZIP_DEFLATED) as archive:
            for track in tracks:
                path = file_under(source, track["file"])
                if sha(path) != track["sha256"]:
                    raise ValueError(f"MP3 checksum mismatch: {path.name}")
                archive.write(path, track["file"])
                clips = []
                players = []
                for i, line in enumerate(report[track["id"]]["lines"], 1):
                    take, = [take for take in line["takes"]
                             if take["seed"] == line["selected_seed"]]
                    cleaned = file_under(source / "cleaned", take["id"] + ".wav")
                    if sha(cleaned) != take["postprocess"]["sha256"]:
                        raise ValueError(f"Clip checksum mismatch: {cleaned.name}")
                    clip = scratch / "line.mp3"
                    ff("-i", cleaned, "-c:a", "libmp3lame", "-b:a", "128k", clip)
                    relative = f'audio/clips/{track["id"]}/{i:02d}.mp3'
                    archive.write(clip, relative)
                    clips.append({"file": relative, "speaker": line["speaker"],
                                  "text": line["text"], "sha256": sha(clip)})
                    label = html.escape(f'{line["speaker"]} · {line["text"]}')
                    players.append(f'<li>{label}<br><audio controls preload="none" src="{relative}"></audio></li>')
                track["clips"] = clips
                title = html.escape(track["id"])
                url = html.escape(track["file"], quote=True)
                sections.append(f'<section><h2>{title}</h2><audio controls preload="none" src="{url}"></audio>'
                                f'<ol>{"".join(players)}</ol></section>')
            archive.writestr("audio-map.preview.json", json.dumps({
                "schema": 1, "mode": "preview-only", "publication_allowed": False,
                "tracks": tracks,
            }, indent=2, ensure_ascii=False))
            archive.write(report_path, "qa-report.json")
            archive.writestr("index.html", '<!doctype html><html lang="en"><meta charset="utf-8">'
                             '<meta name="viewport" content="width=device-width, initial-scale=1">'
                             '<title>Directed voice preview</title><body><h1>Directed voice preview</h1>'
                             + "".join(sections) + '</body></html>')
        with ZipFile(result) as archive:
            if archive.testzip() is not None:
                raise ValueError("ZIP checksum failure")
        result.replace(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    export(args.source, args.target)
