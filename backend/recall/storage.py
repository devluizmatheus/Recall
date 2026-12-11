import secrets
from http import HTTPStatus
from pathlib import Path

from fastapi import HTTPException, UploadFile

MEDIA_DIR = Path('media')
ALLOWED_TYPES = {
    'image/png': '.png',
    'image/jpeg': '.jpg',
    'image/webp': '.webp',
}
MAX_SIZE = 2 * 1024 * 1024  # 2 MB


async def save_image(file: UploadFile, folder: str) -> str:
    extension = ALLOWED_TYPES.get(file.content_type)
    if not extension:
        raise HTTPException(
            status_code=HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
            detail='A imagem precisa ser PNG, JPG ou WebP',
        )

    content = await file.read(MAX_SIZE + 1)
    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
            detail='A imagem pode ter no máximo 2 MB',
        )

    directory = MEDIA_DIR / folder
    directory.mkdir(parents=True, exist_ok=True)

    name = f'{secrets.token_hex(16)}{extension}'
    (directory / name).write_bytes(content)

    return f'/media/{folder}/{name}'


def delete_image(path: str | None) -> None:
    if not path or not path.startswith('/media/'):
        return
    (MEDIA_DIR / path.removeprefix('/media/')).unlink(missing_ok=True)