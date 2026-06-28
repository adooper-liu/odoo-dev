from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    # --- AI Response Preferences ---
    response_language = fields.Selection(
        [
            ('auto', 'Auto-detect (from user language)'),
            ('zh', 'Chinese (Simplified)'),
            ('zh_TW', 'Chinese (Traditional)'),
            ('en', 'English'),
            ('ja', 'Japanese'),
            ('ko', 'Korean'),
            ('fr', 'French'),
            ('de', 'German'),
            ('es', 'Spanish'),
            ('pt_BR', 'Portuguese (Brazil)'),
            ('ar', 'Arabic'),
            ('ru', 'Russian'),
            ('it', 'Italian'),
        ],
        string="Response Language",
        config_parameter='ai.response_language',
        default='auto',
        help="Control the language of AI responses. 'Auto-detect' uses the user's language setting.",
        groups='base.group_system',
    )
    show_thinking = fields.Boolean(
        string="Show Thinking Process",
        config_parameter='ai.show_thinking',
        default=False,
        help="If enabled, the AI's internal reasoning/thinking process will be displayed in responses. "
             "Some local models (e.g. Qwen) include thinking tags in their output.",
        groups='base.group_system',
    )
    enhanced_style = fields.Boolean(
        string="Enhanced Formatting",
        config_parameter='ai.enhanced_style',
        default=True,
        help="Enable enhanced markdown rendering with better code blocks, tables, and list formatting.",
        groups='base.group_system',
    )

    # --- LM Studio Configuration ---

    lmstudio_api_mode = fields.Selection(
        [
            ('lmstudio', 'LM Studio API'),
            ('openai', 'OpenAI-compatible'),
            ('anthropic', 'Anthropic-compatible'),
        ],
        string="API Mode",
        config_parameter='ai.lmstudio_api_mode',
        default='openai',
        help="Select the API endpoint mode that LM Studio is configured to use:\n"
             "- LM Studio API: /api/v1/chat (native)\n"
             "- OpenAI-compatible: /v1/chat/completions (default)\n"
             "- Anthropic-compatible: /v1/messages",
        groups='base.group_system',
    )
    lmstudio_base_url = fields.Char(
        string="LM Studio Base URL",
        config_parameter='ai.lmstudio_base_url',
        default='http://localhost:1234/v1',
        help="Base URL of your LM Studio server (default: http://localhost:1234/v1). "
             "Make sure LM Studio is running with the server enabled.",
        groups='base.group_system',
    )
    lmstudio_key = fields.Char(
        string="LM Studio API Key",
        config_parameter='ai.lmstudio_key',
        help="Optional API key for LM Studio. Leave empty if no authentication is configured.",
        groups='base.group_system',
    )
    lmstudio_model_name = fields.Char(
        string="LM Studio LLM Model Name",
        config_parameter='ai.lmstudio_model_name',
        default='local-model',
        help="Name of the LLM model loaded in LM Studio (e.g. 'qwen2.5-7b-instruct', "
             "'llama-3.1-8b-instruct'). Must match exactly what LM Studio shows.",
        groups='base.group_system',
    )
    lmstudio_embedding_model = fields.Char(
        string="LM Studio Embedding Model Name",
        config_parameter='ai.lmstudio_embedding_model',
        default='local-model',
        help="Name of the embedding model loaded in LM Studio for RAG functionality. "
             "The model must output 1536-dimensional vectors to be compatible with "
             "the existing embedding storage.",
        groups='base.group_system',
    )

    # Ollama configuration
    ollama_base_url = fields.Char(
        string="Ollama Base URL",
        config_parameter='ai.ollama_base_url',
        default='http://localhost:11434/v1',
        help="Base URL of your Ollama server (default: http://localhost:11434/v1). "
             "Make sure Ollama is running and models are pulled.",
        groups='base.group_system',
    )
    ollama_key = fields.Char(
        string="Ollama API Key",
        config_parameter='ai.ollama_key',
        help="Optional API key for Ollama. Leave empty if no authentication is configured.",
        groups='base.group_system',
    )
    ollama_model_name = fields.Char(
        string="Ollama LLM Model Name",
        config_parameter='ai.ollama_model_name',
        default='qwen2.5:7b',
        help="Name of the LLM model pulled in Ollama (e.g. 'qwen2.5:7b', "
             "'llama3.1:8b', 'mistral:7b'). Use 'ollama list' to see available models.",
        groups='base.group_system',
    )
    ollama_embedding_model = fields.Char(
        string="Ollama Embedding Model Name",
        config_parameter='ai.ollama_embedding_model',
        default='nomic-embed-text',
        help="Name of the embedding model pulled in Ollama for RAG functionality. "
             "Recommended: 'nomic-embed-text' or 'mxbai-embed-large'. "
             "The model must output 1536-dimensional vectors for compatibility.",
        groups='base.group_system',
    )
