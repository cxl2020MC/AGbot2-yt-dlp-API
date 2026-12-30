import asyncio
from typing import Any
from uuid import UUID

from litestar import Litestar, get, post
from litestar.openapi.config import OpenAPIConfig
from litestar.openapi.plugins import ScalarRenderPlugin
from pydantic import BaseModel

import downloader_utils


class Status(BaseModel):
    status: str
    message: str


@get("/")
async def index() -> Status:
    return Status(status="success", message="yt-dlp API 运行正常")


@get("/video_info/{url}")
async def video_info(url: str) -> Any:
    return await asyncio.to_thread(downloader_utils.extract_info, url)


@post("/create_task/{url}")
async def create_task(url: str) -> Any:
    return await asyncio.to_thread(downloader_utils.create_task, url)


@get("/get_task/{uuid}")
async def get_task(uuid: UUID) -> Any:
    return await asyncio.to_thread(downloader_utils.get_task, uuid)


openapi_config = OpenAPIConfig(
    title="yt-dlp API",
    version="1.0.0",
    description="yt-dlp API 接口文档",
    render_plugins=[
        ScalarRenderPlugin(
            options={
                "localization": {
                    "locale": "zh-CN",
                },
            }
        )
    ],
)


app = Litestar(
    [index, video_info, create_task, get_task], openapi_config=openapi_config
)


if __name__ == "__main__":
    from hypercorn.asyncio import serve
    from hypercorn.config import Config

    config = Config()
    config.bind = ["localhost:8080"]

    asyncio.run(serve(app, config, mode="asgi"))  # type: ignore
