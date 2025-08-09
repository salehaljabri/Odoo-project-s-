from odoo import models, fields

class Bed(models.Model):
    _name = 'bed'
    _description = 'Bed'

    name = fields.Integer(string='Bed No')
    room_id = fields.Many2one('room', string='Room')

    _sql_constraints = [
        ('unique_admissions_id','UNIQUE(name)','The admissions_id must be unique.')
    ]

