"""Cat working the night shift: publish the finished picture.

The artwork ships beside this program as entry.png. Running the
program copies those exact bytes to /output/entry.png, which is
where the grader looks for the one square image.
"""

import os
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1_048_576


def check_picture(data: bytes) -> None:
    """Refuse to publish anything but the gated square PNG."""
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    # The IHDR chunk follows the signature: length, type, then the
    # width and height as big-endian 32-bit integers.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit(f"entry.png is {width}x{height}, expected 1024x1024")


def main() -> None:
    here = Path(__file__).resolve().parent
    data = (here / "entry.png").read_bytes()
    check_picture(data)
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    staging = out_dir / ".entry.png.part"
    staging.write_bytes(data)
    os.chmod(staging, 0o644)
    os.replace(staging, target)
    print(f"wrote {target} ({len(data)} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
