"""Build the optional Chapter 15 checks with local compilers, outside the source tree."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "languages"


def check(language, tmp):
    program = tmp / (language + ".exe")

    def run(*args):
        subprocess.run(args, cwd=tmp, check=True)

    if language == "go":
        # The printed method omits the package, imports, and test doubles.
        handler = (ROOT.parent / "reference/plan_handler.go").read_text(encoding="utf-8")
        unit = 'package fleet\nimport ("net/http"; "time")\n' + handler
        (tmp / "handler.go").write_text(unit, encoding="utf-8")
        (tmp / "handler_test.go").write_bytes((SRC / "handler_test.go").read_bytes())
        run("go", "test", "handler.go", "handler_test.go")
        return
    if language == "rust":
        run("rustc", "--test", SRC / "watchdog_test.rs", "-o", program)
    elif language == "cpp":
        run("c++", "-std=c++17", SRC / "frame_age.cpp", "-o", program)
    else:
        run("cc", "-std=c11", ROOT / "check_action.c", "-o", program)
    run(program)


if __name__ == "__main__":
    languages = ("go", "rust", "c", "cpp")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=languages + ("all",), default="all", nargs="?")
    selected = parser.parse_args().language
    with tempfile.TemporaryDirectory(prefix="awsm-check-") as folder:
        for lang in languages if selected == "all" else (selected,):
            check(lang, Path(folder))
            print(lang, "passed")
