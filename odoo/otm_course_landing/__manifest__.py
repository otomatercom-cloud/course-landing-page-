{
    'name': 'Otomater Course Landing Pages',
    'version': '19.0.1.0.0',
    'summary': 'Data-driven course landing pages (Next.js frontend) with lead capture',
    'description': 'Admin-editable course landing pages served as JSON to a Next.js frontend. '
                   'Every section is data: nothing is hardcoded. Leads sync fail-soft to leads.logic.',
    'author': 'Otomater',
    'website': 'https://otomater.com',
    'category': 'Website',
    'license': 'OPL-1',
    'depends': ['base'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/course_page_views.xml',
        'views/course_lead_views.xml',
        'views/menus.xml',
        'data/seed_data.xml',
    ],
    'installable': True,
    'application': True,
}
