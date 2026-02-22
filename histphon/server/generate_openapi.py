import os
from pathlib import Path

from fastapi.openapi.utils import get_openapi
import json

from histphon.server.main import app

default_output_path = os.path.join('histphon', 'server', 'openapi.json')

def generate_openapi_spec(path: Path = default_output_path):
    openapi_spec = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(openapi_spec, f)


if __name__ == '__main__':
    generate_openapi_spec()
