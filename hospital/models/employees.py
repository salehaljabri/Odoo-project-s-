from odoo import models, fields

class Employees(models.Model):
    _name = 'employees'
    _description = 'Employees'

    employee_id = fields.Integer(string='Employee ID')
    jobid = fields.Many2one('jobs', string='Job')
    name = fields.Char(string='Name')
