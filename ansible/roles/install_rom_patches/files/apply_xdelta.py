#!/usr/bin/env python3
"""Apply an xdelta3 (VCDIFF) patch to a base ROM/ISO, with optional CISO (.cso) output.

Usage:
  apply_xdelta.py <base_rom> <patch.xdelta> <output_rom_or_cso> <base_sha1> <out_sha1> [patched_raw_sha256]

Streams hashes so multi-GB disc images do not require multi-GB RAM buffers.
When <output_rom_or_cso> ends in .cso, compresses the verified patched ISO into
a deterministic CISO v1 image (2048-byte blocks, raw deflate level 9, raw-block
fallback when incompressible) before asserting <out_sha1>.
"""
import concurrent.futures
import hashlib
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib


BLOCK_SIZE = 2048


def hash_file(path, algo="sha1", want_crc32=False):
    h = hashlib.new(algo)
    crc = 0
    size = 0
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
            if want_crc32:
                crc = zlib.crc32(chunk, crc)
            size += len(chunk)
    return h.hexdigest(), f"{crc & 0xFFFFFFFF:08X}", size


def _compress_chunk(blocks_bytes):
    out = []
    for off in range(0, len(blocks_bytes), BLOCK_SIZE):
        blk = blocks_bytes[off : off + BLOCK_SIZE]
        if len(blk) < BLOCK_SIZE:
            blk = blk + b"\x00" * (BLOCK_SIZE - len(blk))
        co = zlib.compressobj(9, zlib.DEFLATED, -15)
        comp = co.compress(blk) + co.flush()
        if len(comp) >= BLOCK_SIZE:
            out.append((True, blk))
        else:
            out.append((False, comp))
    return out


def write_cso_v1(iso_path, cso_path):
    total_bytes = os.path.getsize(iso_path)
    if total_bytes % BLOCK_SIZE != 0:
        sys.exit(f"ERROR: ISO size {total_bytes} is not a multiple of {BLOCK_SIZE}.")
    nblocks = total_bytes // BLOCK_SIZE
    header_size = 24
    index_offset = header_size
    data_offset = header_size + 4 * (nblocks + 1)

    def chunk_iter(f, batch_blocks=2048):
        batch_bytes = batch_blocks * BLOCK_SIZE
        while data := f.read(batch_bytes):
            yield data

    index = [0] * (nblocks + 1)
    workers = min(os.cpu_count() or 4, 16)
    with open(iso_path, "rb") as fin, open(cso_path, "wb") as fout:
        fout.write(b"\x00" * data_offset)
        cur_off = data_offset
        blk_idx = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for batch_res in pool.map(_compress_chunk, chunk_iter(fin)):
                for is_raw, payload in batch_res:
                    if cur_off > 0x7FFFFFFF:
                        sys.exit("ERROR: CSO exceeds 2 GiB align=0 limit.")
                    index[blk_idx] = cur_off | (0x80000000 if is_raw else 0)
                    fout.write(payload)
                    cur_off += len(payload)
                    blk_idx += 1
        index[nblocks] = cur_off
        fout.seek(0)
        fout.write(struct.pack("<4sIQIBBxx", b"CISO", header_size, total_bytes, BLOCK_SIZE, 1, 0))
        fout.write(struct.pack(f"<{nblocks + 1}I", *index))


def main():
    if len(sys.argv) not in (6, 7):
        sys.exit(
            "usage: apply_xdelta.py <base_rom> <patch.xdelta> <output_rom> "
            "<base_sha1> <out_sha1> [patched_raw_sha256]"
        )
    base_path, patch_path, out_path, base_sha1, out_sha1 = sys.argv[1:6]
    patched_sha256 = sys.argv[6] if len(sys.argv) == 7 else ""

    if not shutil.which("xdelta3"):
        sys.exit("ERROR: xdelta3 is required to apply .xdelta patches.")

    got_base, base_crc, _ = hash_file(base_path, "sha1", want_crc32=True)
    if got_base != base_sha1:
        sys.exit(
            f"ERROR: base SHA-1 {got_base} (CRC32 {base_crc}) != expected {base_sha1}. Wrong ROM."
        )

    tmp_dir = tempfile.mkdtemp(prefix="dg-xdelta-")
    out_tmp = os.path.join(
        os.path.dirname(os.path.abspath(out_path)),
        f".{os.path.basename(out_path)}.dg-tmp",
    )
    try:
        patched_raw = os.path.join(tmp_dir, "patched.raw")
        subprocess.run(
            ["xdelta3", "-f", "-d", "-s", base_path, patch_path, patched_raw],
            check=True,
        )
        if patched_sha256:
            got_raw256, raw_crc, raw_sz = hash_file(patched_raw, "sha256", want_crc32=True)
            if got_raw256 != patched_sha256:
                sys.exit(
                    f"ERROR: patched image SHA-256 {got_raw256} (CRC32 {raw_crc}, {raw_sz} B) "
                    f"!= expected {patched_sha256}."
                )

        if out_path.lower().endswith(".cso"):
            candidate = os.path.join(tmp_dir, "patched.cso")
            write_cso_v1(patched_raw, candidate)
        else:
            candidate = patched_raw

        got_out, _, out_sz = hash_file(candidate, "sha1")
        if got_out != out_sha1:
            sys.exit(
                f"ERROR: output SHA-1 {got_out} != expected {out_sha1}. "
                "Refusing to write a ROM that does not match the pin."
            )

        shutil.copyfile(candidate, out_tmp)
        os.chmod(out_tmp, 0o644)
        os.replace(out_tmp, out_path)
        print(f"OK: wrote {out_path} ({out_sz} bytes, sha1 {got_out})")
    finally:
        if os.path.exists(out_tmp):
            try:
                os.unlink(out_tmp)
            except OSError:
                pass
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
