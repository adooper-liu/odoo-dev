import logging
from . import models

_logger = logging.getLogger(__name__)


def post_init_hook(env):
    """Called after the module is installed/loaded.
    At this point the registry is fully initialized,
    so we can safely patch field selection attributes.
    """
    _logger.info("post_init_hook: patching ai.agent.llm_model field selection")
    from odoo.addons.ai_lmstudio.models.ai_lmstudio_patch import (
        _patch_agent_llm_model_selection,
        _patch_embedding_field_selection,
    )
    registry = env.registry
    if 'ai.agent' in registry.models:
        _patch_agent_llm_model_selection(registry)
    if 'ai.embedding' in registry.models:
        _patch_embedding_field_selection(registry)
    _logger.info("post_init_hook: done")
