{
    'name': 'إدارة المستشفى',
    'version': '1.0',
    'depends': ['base','website'],
    "data": [
        'security\\security.xml',
        "security\\ir.model.access.csv",
        "data\\sequence.xml",
        'views\\patients_views.xml',
        'views\\templet\\templet.xml',
        'views\\templet\\plt.xml',
        'views\\address.xml',
        'views\\diagnosesds.xml',
        'views\\surgeries.xml',
        'views\\user_activity.xml',
        'views\\admissions.xml',
        'views\\action.xml',
        'views\\conact.xml',
        'views\\templet\\custom_contact_template.xml',

    ],

    'assets':{
        'web.assets_backend':[
            'hospital\\static\\css\\style.css',
            'hospital\\static\\css\\rtl.css',
            ],
    'web.assets_frontend': [
            'hospital\\static\\src\\xlsx.full.min.js',
        ],
    },

    'installable': True,
    'application': True,
}