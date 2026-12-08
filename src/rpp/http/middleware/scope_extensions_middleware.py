class ScopeExtensionsMiddleware:
    """Gives the ASGI scope its `extensions` dict before anything else of the app runs.

    The request context (`connexion_context`: the selected preset, the request schemas) lives in `scope["extensions"]`.
    A server that sends no such key (uvicorn does not, the Starlette test client does) leaves the middleware inside the
    exception handling a scope of their own, so the error handlers, which sit outside them, saw an empty context: no
    preset in the Problem Detail and none of the members of an extension.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            scope.setdefault("extensions", {})
        await self.app(scope, receive, send)
