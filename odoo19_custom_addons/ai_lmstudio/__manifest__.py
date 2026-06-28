{
    'name': 'AI - LM Studio Integration',
    'version': '19.0.1.0.0',
    'category': 'Hidden',
    'summary': 'Add local LM Studio model support to Odoo AI module',
    'description': """
        Extends the Odoo AI module to support local LM Studio models
        for both chat completions and RAG (embedding) functionality.
        LM Studio provides an OpenAI-compatible API server for local models.
    """,
    'depends': ['ai_app'],
    'data': [
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'ai_lmstudio/static/src/**/*',
        ],
    },
    'installable': True,
    'author': 'TID',
    'license': 'LGPL-3',
    'post_init_hook': 'post_init_hook',
}
