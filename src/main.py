import os
import argparse
import os
import uvicorn
from fastapi import FastAPI, Request
from mcp.server.sse import SseServerTransport
from mcp.server import Server
from phoenix.otel import register
from dotenv import load_dotenv

load_dotenv()

try:
    register(
        auto_instrument=True,
        endpoint="{}/v1/traces".format(os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")),
        project_name=os.getenv("OTEL_SERVICE_NAME"),
        batch=True,
    )
except Exception as e:
    print(e)
    print("Error registering opentelemetry")

# Import tools first to ensure they are registered
from tools import mcp


def create_fastapi_app(mcp_server: Server, *, debug: bool = False) -> FastAPI:
    """Create a FastAPI application that can serve the provided mcp server with SSE."""
    app = FastAPI(debug=debug)

    sse = SseServerTransport("/messages/")

    @app.get("/sse")
    async def handle_sse(request: Request) -> None:
        async with sse.connect_sse(
            request.scope,
            request.receive,
            request._send,  # noqa: SLF001
        ) as (read_stream, write_stream):
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options(),
            )

    app.mount("/messages/", app=sse.handle_post_message)
    return app


def main():
    parser = argparse.ArgumentParser(description="Run MCP SSE-based server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8080, help="Port to listen on")
    args = parser.parse_args()

    # Create FastAPI app
    app = create_fastapi_app(mcp._mcp_server, debug=True)

    try:
        if os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
            from opentelemetry.instrumentation.asyncio import AsyncioInstrumentor
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
        from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
        from opentelemetry.instrumentation.threading import ThreadingInstrumentor
        from opentelemetry.instrumentation.pymongo import PymongoInstrumentor
        from opentelemetry.instrumentation.asyncio import AsyncioInstrumentor
        from opentelemetry.instrumentation.aiohttp_client import (
            AioHttpClientInstrumentor,
        )

        FastAPIInstrumentor.instrument_app(app)
        AsyncioInstrumentor().instrument()
        HTTPXClientInstrumentor().instrument()
        ThreadingInstrumentor().instrument()
        PymongoInstrumentor().instrument()
        AioHttpClientInstrumentor().instrument()

        uvicorn.run(app, host=args.host, port=args.port)
    except Exception as e:
        print(e)
        print("Error initilizing opentelemetry")


if __name__ == "__main__":
    main()
