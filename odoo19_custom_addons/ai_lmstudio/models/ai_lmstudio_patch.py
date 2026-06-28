"""
Monkey-patches for adding LM Studio and Ollama support to the Odoo AI module.

This module patches the following components at import time:
- llm_providers: PROVIDERS list and EMBEDDING_MODELS_SELECTION
- LLMApiService: __init__, _get_api_token, _request_llm,
                  _build_tool_call_response, _to_open_ai_tool_schema
- AIAgent: _get_provider, _get_embedding_model, _get_llm_model_selection
"""
import json
import logging
import re

from odoo.addons.ai.utils import llm_providers
from odoo.addons.ai.utils.llm_api_service import LLMApiService
from odoo.addons.ai.models.ai_agent import AIAgent

_logger = logging.getLogger(__name__)

# ============================================================================
# 1. Patch PROVIDERS list - add LM Studio and Ollama as providers
# ============================================================================
llm_providers.PROVIDERS.append(llm_providers.Provider(
    "lmstudio",
    "LM Studio",
    "lmstudio-embedding",
    [("lmstudio-local-model", "LM Studio (Local Model)")],
))

llm_providers.PROVIDERS.append(llm_providers.Provider(
    "ollama",
    "Ollama",
    "ollama-embedding",
    [("ollama-local-model", "Ollama (Local Model)")],
))

# ============================================================================
# 2. Patch EMBEDDING_MODELS_SELECTION - add LM Studio and Ollama embeddings
# ============================================================================
llm_providers.EMBEDDING_MODELS_SELECTION.append(
    ("lmstudio-embedding", "LM Studio")
)
llm_providers.EMBEDDING_MODELS_SELECTION.append(
    ("ollama-embedding", "Ollama")
)

# Also patch the ai_embedding module's reference (same list object, but be safe)
try:
    from odoo.addons.ai.models import ai_embedding as ai_embedding_mod
    if ai_embedding_mod.EMBEDDING_MODELS_SELECTION is llm_providers.EMBEDDING_MODELS_SELECTION:
        pass  # Same list object, already patched
    else:
        ai_embedding_mod.EMBEDDING_MODELS_SELECTION.append(
            ("lmstudio-embedding", "LM Studio")
        )
        ai_embedding_mod.EMBEDDING_MODELS_SELECTION.append(
            ("ollama-embedding", "Ollama")
        )
    # Patch the ORM field's selection attribute directly
    if 'ai.embedding' in AIAgent.env.registry.models if hasattr(AIAgent, 'env') else False:
        embedding_field = AIAgent.env.registry.models['ai.embedding']._fields.get('embedding_model')
        if embedding_field and isinstance(embedding_field.selection, list):
            embedding_field.selection.append(("lmstudio-embedding", "LM Studio"))
            embedding_field.selection.append(("ollama-embedding", "Ollama"))
except (ImportError, AttributeError):
    pass  # Will be handled via registry patching below

# ============================================================================
# 3. Patch LLMApiService
# ============================================================================

_original_llm_init = LLMApiService.__init__
_original_get_api_token = LLMApiService._get_api_token
_original_request_llm = LLMApiService._request_llm
_original_build_tool_call_response = LLMApiService._build_tool_call_response
_original_to_open_ai_tool_schema = LLMApiService._to_open_ai_tool_schema


def _patched_init(self, env, provider='openai'):
    """Patched __init__ to handle LM Studio and Ollama providers."""
    self.provider = provider
    if provider == 'lmstudio':
        base_url = env["ir.config_parameter"].sudo().get_param(
            'ai.lmstudio_base_url', 'http://localhost:1234/v1'
        )
        self.base_url = base_url.rstrip('/')
        self.env = env
    elif provider == 'ollama':
        base_url = env["ir.config_parameter"].sudo().get_param(
            'ai.ollama_base_url', 'http://localhost:11434/v1'
        )
        self.base_url = base_url.rstrip('/')
        self.env = env
    elif provider in ('openai', 'google'):
        # Let original handle these
        _original_llm_init(self, env, provider)
    else:
        raise NotImplementedError(f"Unsupported provider: {provider}")


def _patched_get_api_token(self):
    """Patched _get_api_token to handle LM Studio and Ollama (no real API key needed)."""
    if self.provider == 'lmstudio':
        key = self.env["ir.config_parameter"].sudo().get_param('ai.lmstudio_key', '')
        return key or 'lm-studio'
    if self.provider == 'ollama':
        key = self.env["ir.config_parameter"].sudo().get_param('ai.ollama_key', '')
        return key or 'ollama'
    return _original_get_api_token(self)


def _patched_request_llm(self, *args, **kwargs):
    """Patched _request_llm to route LM Studio and Ollama requests."""
    if self.provider == 'lmstudio':
        return self._request_llm_lmstudio(*args, **kwargs)
    if self.provider == 'ollama':
        return self._request_llm_ollama(*args, **kwargs)
    return _original_request_llm(self, *args, **kwargs)


def _patched_build_tool_call_response(self, tool_call_id, return_value):
    """Patched _build_tool_call_response for LM Studio (same format as OpenAI chat)."""
    if self.provider == 'lmstudio':
        return {
            "role": "tool",
            "content": str(return_value),
            "tool_call_id": tool_call_id,
        }
    return _original_build_tool_call_response(self, tool_call_id, return_value)


def _patched_to_open_ai_tool_schema(self, schema):
    """Patched _to_open_ai_tool_schema - LM Studio doesn't need Responses API transformations."""
    if self.provider == 'lmstudio':
        return schema  # Skip OpenAI Responses-specific transformations
    return _original_to_open_ai_tool_schema(self, schema)


def _request_llm_lmstudio(
    self, llm_model, system_prompts, user_prompts, tools=None,
    files=None, schema=None, temperature=0.2, inputs=(), web_grounding=False,
):
    """
    Make a request to LM Studio using the /chat/completions endpoint.
    LM Studio provides an OpenAI-compatible API for local models.

    Returns: (response_texts, tool_calls, next_inputs)
    - response_texts: list of text strings from the model
    - tool_calls: list of (tool_name, call_id, arguments) tuples
    - next_inputs: list of input dicts for the next iteration
    """
    from odoo.addons.ai.utils.llm_api_service import api_call_logging

    # Get the configured API mode
    api_mode = self.env['ir.config_parameter'].sudo().get_param('ai.lmstudio_api_mode', 'openai')
    
    # Map API mode to endpoint path (relative to base_url)
    # If base_url ends with /v1, we only need the path after /v1
    base_url = self.base_url
    if base_url.endswith('/v1'):
        # Base URL already includes /v1, use relative paths
        endpoint_map = {
            'lmstudio': '/api/v1/chat',
            'openai': '/chat/completions',
            'anthropic': '/messages',
        }
    else:
        # Base URL doesn't include /v1, use full paths
        endpoint_map = {
            'lmstudio': '/api/v1/chat',
            'openai': '/v1/chat/completions',
            'anthropic': '/v1/messages',
        }
    endpoint = endpoint_map.get(api_mode, '/v1/chat/completions')

    messages = []

    # System prompts
    if system_prompts:
        messages.append({
            "role": "system",
            "content": "\n".join(system_prompts),
        })

    # Previous conversation inputs (user/assistant/tool messages)
    if inputs:
        messages.extend(inputs)

    # Current user prompts
    if user_prompts:
        messages.append({
            "role": "user",
            "content": "\n".join(user_prompts),
        })

    body = {
        "model": llm_model,
        "messages": messages,
        "temperature": temperature,
    }

    # Tool definitions (function calling) - only supported in OpenAI-compatible mode
    if tools and api_mode == 'openai':
        body["tools"] = _convert_tools_for_chat_completions(tools)

    # Structured output (JSON schema) - only supported in OpenAI-compatible mode
    if schema and api_mode == 'openai':
        body["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "json_schema",
                "schema": schema,
                "strict": True,
            },
        }

    with api_call_logging(body["messages"], tools):
        llm_response = self._request(
            "post",
            endpoint,
            self._get_base_headers(),
            body,
            timeout=120,  # Local models may need more time
        )

    return _parse_chat_completions_response(llm_response)


def _request_llm_ollama(
    self, llm_model, system_prompts, user_prompts, tools=None,
    files=None, schema=None, temperature=0.2, inputs=(), web_grounding=False,
):
    """
    Make a request to Ollama using the /v1/chat/completions endpoint.
    Ollama provides an OpenAI-compatible API for local models.

    Returns: (response_texts, tool_calls, next_inputs)
    - response_texts: list of text strings from the model
    - tool_calls: list of (tool_name, call_id, arguments) tuples
    - next_inputs: list of input dicts for the next iteration
    """
    from odoo.addons.ai.utils.llm_api_service import api_call_logging

    messages = []

    # System prompts
    if system_prompts:
        messages.append({
            "role": "system",
            "content": "\n".join(system_prompts),
        })

    # Previous conversation inputs (user/assistant/tool messages)
    if inputs:
        messages.extend(inputs)

    # Current user prompts
    if user_prompts:
        messages.append({
            "role": "user",
            "content": "\n".join(user_prompts),
        })

    body = {
        "model": llm_model,
        "messages": messages,
        "temperature": temperature,
    }

    # Tool definitions (function calling) - Ollama supports this in recent versions
    if tools:
        body["tools"] = _convert_tools_for_chat_completions(tools)

    # Structured output (JSON schema) - Ollama may not fully support this yet
    if schema:
        body["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "json_schema",
                "schema": schema,
                "strict": True,
            },
        }

    with api_call_logging(body["messages"], tools):
        llm_response = self._request(
            "post",
            "/chat/completions",  # base_url already includes /v1
            self._get_base_headers(),
            body,
            timeout=120,  # Local models may need more time
        )

    return _parse_chat_completions_response(llm_response)


def _convert_tools_for_chat_completions(tools):
    """
    Convert the internal tools dict to OpenAI chat/completions tool format.

    Input (internal format):
        {tool_name: (description, callback, result_handler, parameter_schema)}

    Output (chat/completions format):
        [{"type": "function", "function": {"name": ..., "description": ..., "parameters": ...}}]
    """
    return [{
        "type": "function",
        "function": {
            "name": tool_name,
            "description": tool_desc,
            "parameters": tool_param_schema,
        },
    } for tool_name, (tool_desc, _, _, tool_param_schema) in tools.items()]


def _parse_chat_completions_response(llm_response):
    """
    Parse a /chat/completions response into the format expected by _request_llm_silent.

    Returns: (response_texts, tool_calls, next_inputs)
    """
    to_call = []
    response = []
    next_inputs = []

    choices = llm_response.get("choices") or []
    for choice in choices:
        message = choice.get("message", {})

        # Parse tool calls
        if tool_calls := message.get("tool_calls"):
            for tc in tool_calls:
                func = tc.get("function", {})
                tool_name = func.get("name", "")
                try:
                    arguments = json.loads(func.get("arguments", "{}"))
                except json.JSONDecodeError:
                    _logger.error("LM Studio: Malformed tool call arguments: %s", func)
                    continue
                call_id = tc.get("id", "")
                to_call.append((tool_name, call_id, arguments))

            # Add assistant message with tool calls to next_inputs
            next_inputs.append(message)

        # Parse text content
        elif text := message.get("content"):
            response.append(text)

    return response, to_call, next_inputs


# Apply LLMApiService patches
LLMApiService.__init__ = _patched_init
LLMApiService._get_api_token = _patched_get_api_token
LLMApiService._request_llm = _patched_request_llm
LLMApiService._build_tool_call_response = _patched_build_tool_call_response
LLMApiService._to_open_ai_tool_schema = _patched_to_open_ai_tool_schema
LLMApiService._request_llm_lmstudio = _request_llm_lmstudio
LLMApiService._request_llm_ollama = _request_llm_ollama

# ============================================================================
# 4. Patch AIAgent methods
# ============================================================================

_original_agent_get_provider = AIAgent._get_provider
_original_agent_get_embedding_model = AIAgent._get_embedding_model


def _patched_get_llm_model_selection(self):
    """
    Patched _get_llm_model_selection to dynamically include the configured
    LM Studio and Ollama model names from ir.config_parameter.
    """
    _logger.info("_patched_get_llm_model_selection called")
    selection = []
    for provider in llm_providers.PROVIDERS:
        if provider.name == 'lmstudio':
            # Read the actual model name from config
            model_name = self.env['ir.config_parameter'].sudo().get_param(
                'ai.lmstudio_model_name', 'local-model'
            )
            _logger.info(f"LM Studio model: {model_name}")
            selection.append((model_name, f"LM Studio ({model_name})"))
        elif provider.name == 'ollama':
            # Read the actual model name from config
            model_name = self.env['ir.config_parameter'].sudo().get_param(
                'ai.ollama_model_name', 'qwen2.5:7b'
            )
            _logger.info(f"Ollama model: {model_name}")
            selection.append((model_name, f"Ollama ({model_name})"))
        else:
            selection.extend(provider.llms)
    _logger.info(f"Final selection: {selection}")
    return selection


def _patched_agent_get_provider(self):
    """
    Patched _get_provider to detect LM Studio and Ollama models.
    If the agent's llm_model matches the configured model name,
    return the corresponding provider.
    """
    self.ensure_one()
    lmstudio_model = self.env['ir.config_parameter'].sudo().get_param(
        'ai.lmstudio_model_name', 'local-model'
    )
    ollama_model = self.env['ir.config_parameter'].sudo().get_param(
        'ai.ollama_model_name', 'qwen2.5:7b'
    )
    if self.llm_model == lmstudio_model:
        return 'lmstudio'
    if self.llm_model == ollama_model:
        return 'ollama'
    return _original_agent_get_provider(self)


def _patched_agent_get_embedding_model(self):
    """
    Patched _get_embedding_model to handle LM Studio and Ollama providers.
    Returns the configured embedding model name.
    """
    self.ensure_one()
    provider = self._get_provider()
    if provider == 'lmstudio':
        return 'lmstudio-embedding'
    if provider == 'ollama':
        return 'ollama-embedding'
    return _original_agent_get_embedding_model(self)


# ============================================================================
# 4b. Conversation Enhancement Patches
# ============================================================================

# --- Response Post-Processing: clean thinking/reasoning tags ---

def _clean_response_text(text):
    """Post-process LLM response text to remove artifacts."""
    # Remove <thinking>...</thinking> blocks (multi-line)
    text = re.sub(r'<thinking>.*?</thinking>', '', text, flags=re.DOTALL | re.IGNORECASE)
    # Remove <reasoning>...</reasoning> blocks
    text = re.sub(r'<reasoning>.*?</reasoning>', '', text, flags=re.DOTALL | re.IGNORECASE)
    # Remove <think>...</think> blocks (alternative format)
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
    # Clean up excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


# Enhanced markdown extras for better rendering
_ENHANCED_MARKDOWN_EXTRAS = [
    'fenced-code-blocks',
    'tables',
    'strike',
    'code-friendly',   # Don't convert _ and ~ to emphasis
    'cuddled-lists',   # Allow tight lists
]

_original_post_ai_response = AIAgent._post_ai_response


def _patched_post_ai_response(self, channel, message):
    """Patched _post_ai_response with response cleaning and enhanced markdown."""
    from odoo.tools.mail import html_sanitize
    try:
        from markdown2 import markdown as md2_markdown
    except ImportError:
        md2_markdown = None
        _logger.warning("markdown2 not available, using plain text")

    _logger.info("_patched_post_ai_response called: message length=%d", len(message) if message else 0)
    _logger.debug("Original message preview: %s", message[:200] if message else "None")

    # Check if thinking display is disabled (default: hide)
    show_thinking = False
    try:
        show_thinking = self.env['ir.config_parameter'].sudo().get_param(
            'ai.show_thinking', 'false').lower() in ('true', '1', 'yes')
    except Exception:
        pass

    # Clean response text (remove thinking/reasoning tags)
    if not show_thinking:
        message = _clean_response_text(message)

    if not message:
        return  # Empty response after cleaning

    # Check if enhanced style is enabled (default: true)
    enhanced = True
    try:
        enhanced = self.env['ir.config_parameter'].sudo().get_param(
            'ai.enhanced_style', 'true').lower() in ('true', '1', 'yes')
    except Exception:
        pass

    # Convert markdown to HTML with enhanced extras
    extras = _ENHANCED_MARKDOWN_EXTRAS if enhanced else ['fenced-code-blocks', 'tables', 'strike']
    if md2_markdown:
        raw_html = md2_markdown(message, extras=extras)
        formatted_message = html_sanitize(raw_html)
        _logger.debug("Converted markdown to HTML: %d chars -> %d chars", len(message), len(formatted_message))
    else:
        formatted_message = html_sanitize(message)
        _logger.warning("markdown2 not available, using sanitized plain text")

    channel.sudo().message_post(
        author_id=self.partner_id.id,
        body=formatted_message,
        message_type='comment',
        silent=True,
        subtype_xmlid='mail.mt_comment'
    )


# --- System Context Enhancement: language + response guidelines ---

_original_build_system_context = AIAgent._build_system_context

# Language code to display name mapping
_LANG_MAP = {
    'zh': 'Chinese (Simplified, 简体中文)',
    'zh_CN': 'Chinese (Simplified, 简体中文)',
    'zh_TW': 'Chinese (Traditional, 繁體中文)',
    'en': 'English',
    'ja': 'Japanese (日本語)',
    'ko': 'Korean (한국어)',
    'fr': 'French (Français)',
    'de': 'German (Deutsch)',
    'es': 'Spanish (Español)',
    'pt': 'Portuguese (Português)',
    'pt_BR': 'Portuguese (Português do Brasil)',
    'ar': 'Arabic (العربية)',
    'ru': 'Russian (Русский)',
    'it': 'Italian (Italiano)',
}

_RESPONSE_GUIDELINES = """

## Response Guidelines
- Structure responses with clear paragraphs and bullet points when listing items.
- For data results, format as a clean markdown table with aligned columns.
- When showing code, always specify the language in fenced code blocks (e.g. ```python).
- Keep responses concise but complete. Avoid unnecessary verbosity.
- If the user's query is ambiguous, ask for clarification before answering.
- Use the user's name when appropriate for a more personal touch.
- Avoid using HTML elements in your response; use markdown formatting instead.
""".strip()


def _patched_build_system_context(self, extra_system_context=""):
    """Patched _build_system_context to add language instructions and response guidelines."""
    messages = _original_build_system_context(self, extra_system_context)

    # --- Language instruction ---
    response_lang = 'auto'
    try:
        response_lang = self.env['ir.config_parameter'].sudo().get_param(
            'ai.response_language', 'auto')
    except Exception:
        pass

    lang_instruction = ""
    if response_lang == 'auto':
        # Detect user language from Odoo user settings
        user_lang = self.env.user.lang or ''  # e.g. 'zh_CN'
        if user_lang.startswith('zh'):
            lang_instruction = (
                "\n\nIMPORTANT: Always respond in Chinese (Simplified, 简体中文). "
                "Use natural, friendly tone. Avoid literal translations from English. "
                "Use Chinese punctuation marks (，。！？：；) instead of English ones."
            )
        elif user_lang:
            lang_name = _LANG_MAP.get(user_lang, user_lang)
            lang_instruction = (
                f"\n\nIMPORTANT: Always respond in {lang_name}. "
                "Use natural, friendly tone."
            )
        else:
            lang_instruction = (
                "\n\nIMPORTANT: Always respond in the same language as the user's message. "
                "Use natural, friendly tone."
            )
    elif response_lang and response_lang != 'en':
        lang_name = _LANG_MAP.get(response_lang, response_lang)
        lang_instruction = (
            f"\n\nIMPORTANT: Always respond in {lang_name}. "
            "Use natural, friendly tone."
        )

    # Append language instruction to the first system message
    if lang_instruction and messages:
        messages[0] += lang_instruction

    # --- Response guidelines ---
    messages.append(_RESPONSE_GUIDELINES)

    return messages


# Apply conversation enhancement patches
AIAgent._post_ai_response = _patched_post_ai_response
AIAgent._build_system_context = _patched_build_system_context

# Apply AIAgent provider/model patches
AIAgent._get_provider = _patched_agent_get_provider
AIAgent._get_embedding_model = _patched_agent_get_embedding_model
AIAgent._get_llm_model_selection = _patched_get_llm_model_selection

# ============================================================================
# 5. Patch Registry._setup_models__ to apply field patches after every model setup.
#    This is called during every registry load (including autoreload),
#    after all modules have been imported, so our wrapper is always in place.
# ============================================================================
from odoo.modules.registry import Registry as _RegistryClass


def _patch_agent_llm_model_selection(registry):
    """Patch the ai.agent llm_model field selection callable to use our patched version."""
    try:
        if 'ai.agent' in registry.models:
            model_class = registry.models['ai.agent']
            llm_field = model_class._fields.get('llm_model')
            if llm_field:
                # Replace the selection callable with our patched function.
                llm_field.selection = _patched_get_llm_model_selection
                # Build _selection dict with all known values so that
                # convert_to_cache validation accepts them.
                selection_dict = {
                    'gpt-4o': 'GPT-4o',
                    'gpt-4-turbo': 'GPT-4 Turbo',
                    'gpt-3.5-turbo': 'GPT-3.5 Turbo',
                    'gemini-2.5-flash': 'Gemini 2.5 Flash',
                    'gemini-2.5-pro': 'Gemini 2.5 Pro',
                }
                # Read dynamic model names from DB
                try:
                    import odoo.sql_db as sql_db
                    db_name = registry.db_name
                    db = sql_db.db_connect(db_name)
                    with db.cursor() as cr:
                        cr.execute("SELECT key, value FROM ir_config_parameter WHERE key IN ('ai.lmstudio_model_name', 'ai.ollama_model_name')")
                        for key, value in cr.fetchall():
                            if 'lmstudio' in key:
                                selection_dict[value] = f'LM Studio ({value})'
                            elif 'ollama' in key:
                                selection_dict[value] = f'Ollama ({value})'
                except Exception as db_err:
                    _logger.warning("Could not read dynamic model names from DB: %s", db_err)
                llm_field._selection = selection_dict
                _logger.info("Patched ai.agent.llm_model field selection with values: %s", list(selection_dict.keys()))
    except Exception as e:
        _logger.warning("Could not patch ai.agent.llm_model field: %s", e)


def _patch_embedding_field_selection(registry):
    """Patch the ai.embedding embedding_model field selection to include LM Studio and Ollama."""
    try:
        if 'ai.embedding' in registry.models:
            model_class = registry.models['ai.embedding']
            embedding_field = model_class._fields.get('embedding_model')
            if embedding_field and isinstance(embedding_field.selection, list):
                lmstudio_entry = ("lmstudio-embedding", "LM Studio")
                ollama_entry = ("ollama-embedding", "Ollama")
                if lmstudio_entry not in embedding_field.selection:
                    embedding_field.selection.append(lmstudio_entry)
                    _logger.info("Patched ai.embedding.embedding_model selection with LM Studio")
                if ollama_entry not in embedding_field.selection:
                    embedding_field.selection.append(ollama_entry)
                    _logger.info("Patched ai.embedding.embedding_model selection with Ollama")
    except Exception as e:
        _logger.warning("Could not patch ai.embedding field selection: %s", e)


_original_setup_models = _RegistryClass._setup_models__


def _patched_setup_models(self, cr, model_names=None):
    """Wrap _setup_models__ to apply field patches after model setup completes."""
    result = _original_setup_models(self, cr, model_names)
    # Apply field patches after every model setup (full or incremental).
    # Only patch if the registry has models loaded.
    if hasattr(self, 'models') and self.models:
        try:
            _patch_agent_llm_model_selection(self)
            _patch_embedding_field_selection(self)
        except Exception as e:
            _logger.warning("Error applying field patches in _setup_models__: %s", e)
    return result


_RegistryClass._setup_models__ = _patched_setup_models

_logger.info("LM Studio AI integration patches applied successfully")