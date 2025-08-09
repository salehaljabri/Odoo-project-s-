from odoo import models, fields

class Nationality(models.Model):
    _name = 'nationality'
    _description = 'Nationality'

    nationality_id = fields.Integer(string='Nationality ID')
    name = fields.Char(string='Name')
