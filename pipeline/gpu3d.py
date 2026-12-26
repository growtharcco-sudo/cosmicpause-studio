"""Tiny Metal compute wrapper (macOS only, no installs): runs a .metal ray marcher and returns frames as numpy arrays."""
import ctypes as C, os
import numpy as np
P, U = C.c_void_p, C.c_ulong
_o = C.CDLL("/usr/lib/libobjc.dylib"); C.CDLL("/System/Library/Frameworks/Foundation.framework/Foundation")
_m = C.CDLL("/System/Library/Frameworks/Metal.framework/Metal")
_o.objc_getClass.restype = P; _o.objc_getClass.argtypes = [C.c_char_p]
_o.sel_registerName.restype = P; _o.sel_registerName.argtypes = [C.c_char_p]
_o.objc_autoreleasePoolPush.restype = P; _o.objc_autoreleasePoolPop.argtypes = [P]
_m.MTLCreateSystemDefaultDevice.restype = P
class Size(C.Structure): _fields_ = [("w", U), ("h", U), ("d", U)]


def msg(obj, sel, *args, types=(), res=P):
    f = C.CFUNCTYPE(res, P, P, *types)(("objc_msgSend", _o)); return f(obj, _o.sel_registerName(sel.encode()), *args)
def nsstr(s): return msg(_o.objc_getClass(b"NSString"), "stringWithUTF8String:", s.encode(), types=[C.c_char_p])
def text(ns): return (msg(ns, "UTF8String", res=C.c_char_p) or b"").decode() if ns else ""


class Renderer:
    def __init__(self, src, w, h, n_uniforms=216):
        self.w, self.h = w, h; self.dev = _m.MTLCreateSystemDefaultDevice(); err = P()
        opt = msg(msg(_o.objc_getClass(b"MTLCompileOptions"), "alloc"), "init")
        lib = msg(self.dev, "newLibraryWithSource:options:error:", nsstr(src), opt, C.byref(err), types=[P, P, P])
        if not lib: raise SystemExit("METAL: " + text(msg(err, "localizedDescription"))[:6000])
        self.pso = {}
        for k in ("trace", "resolve"):
            fn = msg(lib, "newFunctionWithName:", nsstr(k), types=[P]); self.pso[k] = msg(self.dev, "newComputePipelineStateWithFunction:error:", fn, C.byref(err), types=[P, P])
            if not self.pso[k]: raise SystemExit("PSO: " + text(msg(err, "localizedDescription")))
        self.q = msg(self.dev, "newCommandQueue")
        self.uni, self.u = self._buf(n_uniforms * 4, np.float32); self.acc, self.a = self._buf(w * h * 16, np.float32); self.out, self.o = self._buf(w * h * 4, np.uint8)

    def _buf(self, n, dt):
        b = msg(self.dev, "newBufferWithLength:options:", n, 0, types=[U, U]); p = msg(b, "contents")
        return b, np.frombuffer((C.c_uint8 * n).from_address(p), dt)

    def _run(self, name, args, w, h):
        cb = msg(self.q, "commandBuffer"); e = msg(cb, "computeCommandEncoder"); msg(e, "setComputePipelineState:", self.pso[name], types=[P])
        for i, b in enumerate((self.uni, self.acc, self.out)): msg(e, "setBuffer:offset:atIndex:", b, 0, i, types=[P, U, U], res=None)
        a = np.asarray(args, np.uint32); msg(e, "setBytes:length:atIndex:", a.ctypes.data, a.nbytes, 3, types=[P, U, U], res=None)
        msg(e, "dispatchThreads:threadsPerThreadgroup:", Size(w, h, 1), Size(8, 8, 1), types=[Size, Size], res=None)
        msg(e, "endEncoding", res=None); msg(cb, "commit", res=None); msg(cb, "waitUntilCompleted", res=None)
        er = msg(cb, "error")
        if er: raise SystemExit("GPU: " + text(msg(er, "localizedDescription")))

    def frame(self, uniforms, spp=4, tiles=6):
        """uniforms: floats for buffer 0 -> (h, w, 3) uint8. Small tiles keep the Mac responsive."""
        pool = _o.objc_autoreleasePoolPush(); self.u[:] = 0; self.u[:len(uniforms)] = uniforms; self.a[:] = 0; th = -(-self.h // tiles)
        for s in range(spp):
            for k in range(tiles):
                y = k * th
                if y < self.h: self._run("trace", [self.w, self.h, y, s], self.w, min(th, self.h - y))
        self._run("resolve", [self.w, self.h, 0, spp], self.w, self.h); _o.objc_autoreleasePoolPop(pool)
        return self.o.reshape(self.h, self.w, 4)[..., :3].copy()
