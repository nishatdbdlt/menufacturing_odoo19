{
    'name': "Smart_Manufacturin",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','mrp', 'stock', 'product', ],

    # always loaded
    'data': [
         'security/ir.model.access.csv',
        'security/manufacturing_security.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/production_order.xml',
        'views/BOM.xml',
        'views/work_center.xml',
        'views/quality.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

