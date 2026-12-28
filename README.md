# sdk-python

Python SDK and examples for WasseL plugins.

## WASI HTTP 0.3 guest SDK

`wassel_sdk.guest` is a small, Pythonic wrapper around the `guest` world from
the public [`sdk-rust/p3/guest-wit`](https://github.com/wasselteam/sdk-rust/tree/article/p3/guest-wit)
directory on the `article` branch. The world is standardized for WASI HTTP 0.3
plugins and imports `wassel:database/sql@0.1.0`.

```python
from wassel_sdk.guest import GuestApplication, Request, Response, query

class Application(GuestApplication):
    def handle_request(self, request: Request) -> Response:
        if request.path == "/hello":
            return Response.json({"hello": "world"})
        if request.path == "/item":
            rows = query("SELECT id, name, value FROM article_item WHERE id = 1")
            return Response.json(rows)
        return Response.text("Not Found", status=404)
```

Save the plugin as `app.py` (the exported class must be named `Application`).
`Request` exposes `method`, path-only `path`, `query`, and UTF-8 `body`.
`Response` provides `text`, `html`, and `json` constructors. `query()` passes
positional text parameters to PostgreSQL, returns rows of nullable strings, and
raises `DatabaseError` for database errors.

### Build and link

Get the public guest WIT and linker from the `article` branch of
[`wasselteam/sdk-rust`](https://github.com/wasselteam/sdk-rust/tree/article):

```sh
git clone --branch article https://github.com/wasselteam/sdk-rust.git
```

Install the pinned componentizer and build the guest component. The wrapper
imports componentize-py's generated bindings from the top-level virtual module
`wassel_sdk_guest_wit`, so pass `--world-module wassel_sdk_guest_wit` and do
not bundle generated binding stubs. Stage only the guest SDK alongside `app.py`
so the legacy SDK's `componentize-py.toml` is not picked up as WIT input:

```sh
python3 -m pip install "componentize-py==0.23.0"
stage="$(mktemp -d)"
mkdir -p "$stage/wassel_sdk"
cp src/wassel_sdk/__init__.py "$stage/wassel_sdk/"
cp -R src/wassel_sdk/guest "$stage/wassel_sdk/guest"
cp src/componentize_py_types.py app.py "$stage/"
componentize-py \
  -d path/to/sdk-rust/p3/guest-wit \
  -w guest \
  --world-module wassel_sdk_guest_wit \
  componentize app \
  -p "$stage" \
  -o guest.wasm
```

To export native WASI HTTP 0.3, link the guest component with the public
[`p3/link.sh`](https://github.com/wasselteam/sdk-rust/blob/article/p3/link.sh)
script (requires Rust, `wasm32-unknown-unknown`, Bash, `flock`, and
`wasm-tools` 1.264.0 on `PATH`; see
[`sdk-rust/p3/README.md`](https://github.com/wasselteam/sdk-rust/blob/article/p3/README.md)):

```sh
path/to/sdk-rust/p3/link.sh guest.wasm plugin.wasm
```

The resulting `plugin.wasm` exports `wasi:http/handler@0.3.0`.
