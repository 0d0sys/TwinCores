#!/usr/bin/env python3
"""Patch WebNowPlaying-Rainmeter v3 plugin DLLs that were shipped as DEBUG builds.

Upstream bug (github.com/keifufu/WebNowPlaying-Rainmeter, issue #40, open as of
2026-12-02): CMakeLists.txt hardcodes `set(CMAKE_BUILD_TYPE Debug)` AFTER the
command line, so a plain set() overrides -DCMAKE_BUILD_TYPE=Release and every
distributed DLL links the DEBUG CRT (MSVCP140D.dll, VCRUNTIME140D.dll,
ucrtbased.dll, ...). Debug CRT is not redistributable -> LoadLibrary fails with
error 126 on any machine without Visual Studio.

This tool rewrites the copy in place of the original:
  1. Import-descriptor DLL names -> release counterparts (each fits in place,
     one char shorter + NUL).
  2. Debug-only imported symbols -> safe release equivalents:
       _malloc_dbg/_calloc_dbg/_free_dbg -> malloc/calloc/free (x64: extra
         debug args are simply ignored)
       _CrtSetReportHook2/_CrtDbgReport/_CrtDbgReportW -> _errno (no deref,
         dead debug path anyway)
  3. std::_Crt_new_delete::operator new/delete (imported from the C++ runtime,
     which does NOT re-export malloc/free in release): their IAT slots are
     re-homed into a NEW ucrtbase.dll import descriptor. The MSVCP140 slots
     get a harmless placeholder binding that the new descriptor overwrites
     during load. Structures live in the .text raw-slack zeros (mapped).
  4. PE checksum recomputed.

Usage:  python wnp-release-patch.py <in.dll> <out.dll>
Verify the result: every import must resolve against release runtimes
(see PROJECT-BOOKMARK.md fact 43). Deploy to %APPDATA%\\Rainmeter\\Plugins\\
then !RefreshApp.
"""
import struct, sys

DLL_RENAMES = [
    (b'ucrtbased.dll\x00',             b'ucrtbase.dll\x00'),
    (b'MSVCP140D.dll\x00',             b'MSVCP140.dll\x00'),
    (b'MSVCP140D_ATOMIC_WAIT.dll\x00', b'MSVCP140_ATOMIC_WAIT.dll\x00'),
    (b'VCRUNTIME140D.dll\x00',         b'VCRUNTIME140.dll\x00'),
    (b'VCRUNTIME140_1D.dll\x00',       b'VCRUNTIME140_1.dll\x00'),
    # debug operator new/delete -> plain C allocators (strings reused by the
    # new ucrtbase descriptor; the C++ descriptor entries are neutralized)
    (b'??3_Crt_new_delete@std@@SAXPEAX@Z\x00',  b'free\x00'),
    (b'??2_Crt_new_delete@std@@SAPEAX_K@Z\x00', b'malloc\x00'),
]
SYM_RENAMES = [
    (b'_malloc_dbg\x00',        b'malloc\x00'),
    (b'_calloc_dbg\x00',        b'calloc\x00'),
    (b'_free_dbg\x00',          b'free\x00'),
    (b'_CrtSetReportHook2\x00', b'_errno\x00'),
    (b'_CrtDbgReportW\x00',     b'_errno\x00'),
    (b'_CrtDbgReport\x00',      b'_errno\x00'),
]

def replace_all(data, old, new):
    n, start = 0, 0
    while True:
        idx = data.find(old, start)
        if idx < 0: return n
        data[idx:idx+len(new)] = new
        n += 1; start = idx + len(new)

def main(src_path, dst_path):
    data = bytearray(open(src_path, 'rb').read())
    e = struct.unpack_from('<I', data, 0x3C)[0]
    coff = e + 4
    nsec = struct.unpack_from('<H', data, coff+2)[0]
    optsize = struct.unpack_from('<H', data, coff+16)[0]
    opt = coff + 20
    dd_off = opt + 112
    sec_off = opt + optsize
    secs = []
    for i in range(nsec):
        s = sec_off + i*40
        vsize, vaddr, rawsize, rawptr = struct.unpack_from('<IIII', data, s+8)
        secs.append((vaddr, vsize, rawptr, rawsize))
    def rva2off(rva):
        for vaddr, vsize, rawptr, rawsize in secs:
            if vaddr <= rva < vaddr + max(vsize, rawsize):
                return rawptr + (rva - vaddr)
        raise ValueError(hex(rva))

    import_rva, import_size = struct.unpack_from('<II', data, dd_off + 8)

    for old, new in DLL_RENAMES + SYM_RENAMES:
        n = replace_all(data, old, new)
        assert n >= 1, f"pattern not found: {old!r}"
        print(f"  {old[:-1].decode(errors='replace')[:40]} -> {new[:-1].decode()} x{n}")

    off = rva2off(import_rva)
    descs = []
    i = 0
    while True:
        oft, ts, fwd, nameRva, ft = struct.unpack_from('<IIIII', data, off + i*20)
        if nameRva == 0: break
        noff = rva2off(nameRva)
        descs.append(dict(oft=oft, ts=ts, fwd=fwd, nameRva=nameRva, ft=ft,
                          name=bytes(data[noff:data.index(b'\x00', noff)]).decode()))
        i += 1

    mcp = next(d for d in descs if d['name'] == 'MSVCP140.dll')
    ucr = next(d for d in descs if d['name'] == 'ucrtbase.dll')

    # find the re-homed free/malloc slots inside the MSVCP140 descriptor
    t = rva2off(mcp['oft'])
    slots = {}; hn = {}
    j = 0
    while True:
        tval = struct.unpack_from('<Q', data, t + j*8)[0]
        if tval == 0: break
        r = tval & 0x7FFFFFFFFFFFFFFF
        so = rva2off(r)
        sym = bytes(data[so+2:data.index(b'\x00', so+2)]).decode()
        if sym in ('free', 'malloc'):
            slots[sym] = mcp['ft'] + j*8; hn[sym] = r
        j += 1
    assert set(slots) == {'free', 'malloc'} and slots['malloc'] == slots['free'] + 8, slots

    # neutralize both entries inside the MSVCP140 descriptor with a placeholder
    # that resolves against MSVCP140 (overwritten by the ucrtbase descriptor)
    placeholder = struct.unpack_from('<Q', data, t)[0] & 0x7FFFFFFFFFFFFFFF
    oft_off, ft_off = rva2off(mcp['oft']), rva2off(mcp['ft'])
    for j2 in range(j):
        cur = struct.unpack_from('<Q', data, oft_off + j2*8)[0] & 0x7FFFFFFFFFFFFFFF
        if cur in hn.values():
            struct.pack_into('<Q', data, oft_off + j2*8, placeholder)
            struct.pack_into('<Q', data, ft_off + j2*8, placeholder)

    # host structures in .text raw slack (mapped, loader-read only;
    # first section is .text in this binary)
    vsize0, vaddr0, rawptr0, rawsize0 = secs[0]
    slack_off = rawptr0 + min(vsize0, rawsize0)
    slack_rva = vaddr0 + (slack_off - rawptr0)
    slack_len = rawsize0 - min(vsize0, rawsize0)

    n_desc = len(descs) + 1
    dir_bytes = 20 * (n_desc + 1)
    u_oft_off = slack_off + dir_bytes
    u_oft_rva = slack_rva + dir_bytes
    assert u_oft_off + 24 <= slack_off + slack_len, "not enough .text slack"

    struct.pack_into('<Q', data, u_oft_off + 0, hn['free'])
    struct.pack_into('<Q', data, u_oft_off + 8, hn['malloc'])
    struct.pack_into('<Q', data, u_oft_off + 16, 0)

    out = bytearray()
    inserted = False
    for d in descs:
        out += struct.pack('<IIIII', d['oft'], d['ts'], d['fwd'], d['nameRva'], d['ft'])
        if d['name'] == 'MSVCP140.dll' and not inserted:
            # FirstThunk points DIRECTLY at the adjacent real IAT slots
            out += struct.pack('<IIIII', u_oft_rva, 0, 0, ucr['nameRva'], slots['free'])
            inserted = True
    assert inserted
    out += b'\x00' * 20
    data[slack_off:slack_off+len(out)] = out
    struct.pack_into('<II', data, dd_off + 8, slack_rva, len(out))
    print(f"  import dir -> RVA {slack_rva:#x} ({n_desc} descriptors + term)")

    # PE checksum
    struct.pack_into('<I', data, opt + 64, 0)
    if len(data) & 1: data.append(0)
    chk = 0
    for i2 in range(0, len(data), 2):
        chk += data[i2] | (data[i2+1] << 8)
        chk = (chk & 0xFFFF) + (chk >> 16)
    chk = (chk & 0xFFFF) + (chk >> 16) + len(data)
    struct.pack_into('<I', data, opt + 64, chk & 0xFFFFFFFF)

    open(dst_path, 'wb').write(bytes(data))
    print(f"written: {dst_path}")

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
