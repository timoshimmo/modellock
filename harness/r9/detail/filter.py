"""Open Image Denoise 2 CPU RT filter. For the fixed synthetic lab frames only."""

import ctypes as c
import os
from pathlib import Path
import numpy as np


def guided(rgb, albedo, normal):
    for data in (albedo, normal):
        if (
            data.shape != (192, 288, 3)
            or not np.isfinite(data).all()
            or abs(data).max() > 1
        ):
            raise ValueError("invalid guide")
    if albedo.min() < 0:
        raise ValueError("negative reflectance")
    aux = np.ascontiguousarray(albedo, dtype=np.float32)
    normals = np.ascontiguousarray(normal, dtype=np.float32)
    if rgb.shape != (192, 288, 3) or not np.isfinite(rgb).all() or rgb.min() < 0:
        raise ValueError("linear RGB")
    src = np.array(rgb, dtype=np.float32, order="C", copy=True)
    dst = np.full_like(src, np.nan)
    lib = c.CDLL(str(Path(os.environ["OIDN_LIB"]).resolve(strict=True)))
    ptr = c.c_void_p
    size = c.c_size_t
    name = c.c_char_p

    def fn(symbol, ret, *types):
        f = getattr(lib, "oidn" + symbol)
        f.restype = ret
        f.argtypes = types
        return f

    dev = fn("NewDevice", ptr, c.c_int)(1)  # OIDN_DEVICE_TYPE_CPU
    if not dev:
        raise RuntimeError("OIDN CPU unavailable")

    def check():
        message = name()
        if fn("GetDeviceError", c.c_int, ptr, c.POINTER(name))(dev, c.byref(message)):
            raise RuntimeError(message.value)

    filt = None
    try:
        fn("SetDeviceInt", None, ptr, name, c.c_int)(dev, b"numThreads", 2)
        fn("CommitDevice", None, ptr)(dev)
        check()
        filt = fn("NewFilter", ptr, ptr, name)(dev, b"RT")
        check()
        if not filt:
            raise RuntimeError("RT filter")
        attach = fn(
            "SetSharedFilterImage",
            None,
            ptr,
            name,
            ptr,
            c.c_int,
            size,
            size,
            size,
            size,
            size,
        )
        for channel, image in (
            (b"color", src),
            (b"albedo", aux),
            (b"normal", normals),
            (b"output", dst),
        ):
            attach(
                filt, channel, image.ctypes.data, 3, 288, 192, 0, 0, 0
            )  # OIDN_FORMAT_FLOAT3
        fn("SetFilterBool", None, ptr, name, c.c_bool)(filt, b"hdr", True)
        fn("SetFilterBool", None, ptr, name, c.c_bool)(filt, b"cleanAux", True)
        fn("CommitFilter", None, ptr)(filt)
        check()
        fn("ExecuteFilter", None, ptr)(filt)
        check()
        if not np.isfinite(dst).all() or dst.min() < 0 or not dst.any():
            raise ValueError("invalid filtered frame")
        return dst.astype(float)
    finally:
        if filt:
            fn("ReleaseFilter", None, ptr)(filt)
        fn("ReleaseDevice", None, ptr)(dev)
