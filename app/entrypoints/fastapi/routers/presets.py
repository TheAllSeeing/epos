from fastapi import APIRouter

from app.entrypoints.fastapi.routers.preset_tag_collections import PresetTagCollectionsRouter
from app.entrypoints.fastapi.routers.preset_tags import PresetTagsRouter


class PresetsRouter(APIRouter):
    def __init__(self, preset_tags_router: PresetTagsRouter, preset_tag_collections_router: PresetTagCollectionsRouter):
        super().__init__()
        self.include_router(preset_tags_router, prefix="/tags")
        self.include_router(preset_tag_collections_router, prefix="/tag-collections")