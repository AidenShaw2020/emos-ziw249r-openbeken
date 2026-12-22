"""Build the EMOS RGB156 OTA file locally on Linux. No flash or upload."""
import hashlib
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = Path(__file__).resolve().parent
REV = "2d1e67227bb21eba531d422e5c0434c21793951a"
VERSION = "1.18.326-RGB156"
NAME = "OpenBK7231N_" + VERSION


def check_rbl(data, raw_size):
    if data[:8] != b"RBL\0\x02\x01\0\0" or len(data) <= 96:
        raise ValueError("Unexpected RBL format")
    for start, end, expected in [(12, 28, b"app"), (28, 52, VERSION.encode())]:
        if not data[start:end].startswith(expected + b"\0"):
            raise ValueError("Wrong partition or version")
    crc, _, raw, size, header_crc = struct.unpack_from("<5I", data, 76)
    if raw != raw_size or size != len(data) - 96:
        raise ValueError("Wrong application or payload size")
    if zlib.crc32(data[:92]) != header_crc or zlib.crc32(data[96:]) != crc:
        raise ValueError("RBL CRC mismatch")


def prepare(data, raw_size):
    check_rbl(data, raw_size)
    # The Linux SDK packer leaves variable bytes after the string terminators.
    header = bytearray(data[:92])
    header[12:28] = b"app".ljust(16, b"\0")
    header[28:52] = VERSION.encode().ljust(24, b"\0")
    result = bytes(header) + struct.pack("<I", zlib.crc32(header)) + data[96:]
    check_rbl(result, raw_size)
    if data[96:] != result[96:]:
        raise ValueError("Unexpected payload change")
    return result


def main():
    out = Path(NAME + ".rbl")
    if out.exists():
        sys.exit(f"{out} already exists. Choose a new working directory.")
    with tempfile.TemporaryDirectory(prefix="rgb156-") as tmp:
        root = Path(tmp)

        def run(*cmd):
            subprocess.run(cmd, cwd=root, check=True)

        run("git", "init", "-q")
        run("git", "fetch", "--depth=1",
            "https://github.com/openshwprojects/OpenBK7231T_App.git", REV)
        run("git", "checkout", "--detach", REV)
        run("git", "apply", HERE / "EMOS-RGB156.patch")
        run(sys.executable, HERE / "test.py", root)
        run("cc", "test.c", "-o", "test-rgb156")
        run("./test-rgb156")
        run("git", "submodule", "update", "--init", "--depth=1",
            "sdk/OpenBK7231N", "libraries/berry")
        run("make", "CURRENT_TIME=" + VERSION, "APP_VERSION=" + VERSION,
            "APP_NAME=OpenBK7231N", "VARIANT=", "OpenBK7231N")
        folder = root / "output" / VERSION
        blob = (folder / (NAME + ".rbl")).read_bytes()
        result = prepare(blob, (folder / (NAME + ".bin")).stat().st_size)
        with out.open("xb") as stream:
            stream.write(result)
        print(hashlib.sha256(result).hexdigest(), out)


if __name__ == "__main__":
    main()
