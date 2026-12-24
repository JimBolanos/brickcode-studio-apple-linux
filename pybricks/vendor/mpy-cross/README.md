# mpy-cross, compiled to WebAssembly

From the npm package [`@pybricks/mpy-cross-v6`](https://www.npmjs.com/package/@pybricks/mpy-cross-v6)
2.0.0, built by the Pybricks authors from
[pybricks-micropython](https://github.com/pybricks/pybricks-micropython/tree/master/npm/mpy-cross).
MIT licence, in `LICENSE`.

It is the same compiler code.pybricks.com uses: it turns the Python the blocks
write into MicroPython bytecode (MPY ABI v6), which is what a hub running
Pybricks 3.2 or later accepts. `build.py` inlines both files into
`inventor-blocks.html`, the wasm as base64, so the page compiles offline from a
`file://` URL. Only `mpy-cross-v6.js` and `mpy-cross-v6.wasm` are used; they are
the package's `build/` files, unchanged.
