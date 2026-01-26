from fastapi.openapi.utils import get_openapi
import json

from histphon.server.main import app


def generate_openapi_spec(path: str = 'openapi.json'):
    openapi_spec = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    with open(path, 'w') as f:
        json.dump(openapi_spec, f)


if __name__ == '__main__':
    generate_openapi_spec()
