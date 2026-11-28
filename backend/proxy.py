import requests

from fastapi import FastAPI, Request
from fastapi.responses import Response, JSONResponse
from starlette.concurrency import run_in_threadpool

app = FastAPI()

TARGET = "https://api.dipvault.com"

EXCLUDED_HEADERS = {
    "host",
    "connection",
    "keep-alive",
    "transfer-encoding",
    "content-length",
    "content-encoding",
    "accept-encoding",
    "upgrade",
    "te",
    "trailer",
    "proxy-authorization",
    "proxy-authenticate",
}


@app.api_route(
    "/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"],
)
async def proxy(request: Request, path: str):
    url = TARGET + request.url.path

    if request.url.query:
        url += "?" + request.url.query

    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() not in EXCLUDED_HEADERS
    }

    body = await request.body()

    try:
        upstream = await run_in_threadpool(
            requests.request,
            method=request.method,
            url=url,
            headers=headers,
            data=body,
            allow_redirects=False,
            timeout=(10, 120),
        )
    except requests.RequestException:
        return JSONResponse(
            status_code=502,
            content={"detail": "DipVault server temporarily unavailable"},
        )

    response_headers = {
        key: value
        for key, value in upstream.headers.items()
        if key.lower() not in EXCLUDED_HEADERS
    }

    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
    )