from odoo import models, fields,api

class DiagnosesType(models.Model):
    _name = 'diagnoses.type'
    _description = 'Diagnoses Type'

    name = fields.Selection(       
            selection=[
            ('مبدئي', 'مبدئي'),
            ('نهائي', 'نهائي')
        ],
        string='نوع التشخيص')