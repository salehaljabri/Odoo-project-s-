from odoo import models, fields

class MaritalStatus(models.Model):
    _name = 'marital.status'
    _description = 'Marital Status'

    marital_status_id = fields.Integer(string='Marital Status ID')
    name = fields.Selection([("متزوج", "متزوج"), ("أعزب", "أعزب"), ("مطلق", "مطلق"), ("أرمل", "أرمل")])
