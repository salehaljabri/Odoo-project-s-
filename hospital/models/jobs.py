from odoo import models, fields

class Jobs(models.Model):
    _name = 'jobs'
    _description = 'Jobs'

    jobid = fields.Integer(string='Job ID')
    name = fields.Selection(        
        selection=[
            ('دكتور', 'دكتور'),
            ('موظف', 'موظف'),
        ],
        string='الوظيفة')
    
