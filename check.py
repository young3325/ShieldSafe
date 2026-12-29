"""Offline ShieldSafe baseline. Omit the path to try the bundled sample."""
import argparse
import locale
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "skills/shield-safe/scripts"))
import audit


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("project", nargs="?", help="Application folder / 점검할 앱 폴더")
    language = (locale.getlocale()[0] or "").lower().split("_")[0]
    parser.add_argument("--lang", choices=["ko", "en"],
                        default="ko" if language in ("ko", "korean") else "en")
    args = parser.parse_args()
    ko = args.lang == "ko"
    if args.project is None:
        target = ROOT / "examples/app"
        print("예제만 점검합니다. 내 앱을 점검하려면 명령 끝에 앱 폴더 경로를 추가하세요."
              if ko else "Sample only. Add your app folder to the command to check your own project.")
    elif not args.project.strip():
        parser.error("Provide a folder / 앱 폴더 경로를 입력하세요")
    else:
        target = Path(args.project)
    result = audit.main(["--baseline", "--lang", args.lang, "--", str(target)])
    if args.project is None and result == 3:
        print("예제에는 증빙이 빠져 있어 미완료(3)가 정상입니다."
              if ko else "The sample lacks evidence. INCOMPLETE (3) is expected.")
    if result == 2:
        print("폴더 경로와 읽기 권한을 확인하세요." if ko else
              "Check the folder path and read permissions.", file=sys.stderr)
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    sys.exit(main())
