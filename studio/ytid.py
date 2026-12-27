"""YouTube ids may start with a dash ("-R2NAebuYKw"); argparse then reads them as an option and the command stops (Dec 27).

argv(list) puts such ids behind "--" so a command takes them like any other id. Used by the commands that take a video id by hand."""
import re
import sys

_ID = re.compile(r"-[A-Za-z0-9_-]{10}")


def argv(args=None):
    args = list(sys.argv[1:] if args is None else args)
    if "--" in args:
        return args
    ids = [a for i, a in enumerate(args) if _ID.fullmatch(a) and not a.startswith("--")
           and not (i and args[i - 1].startswith("--") and "=" not in args[i - 1] and args[i - 1] != "--ig")]
    return [a for a in args if a not in ids] + (["--"] + ids if ids else [])
