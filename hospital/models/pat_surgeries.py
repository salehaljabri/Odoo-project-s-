from odoo import models, fields

class PatSurgeries(models.Model):
    _name = 'pat.surgeries'
    _description = 'Patient Surgeries'

    admission_id = fields.Many2one('admissions.details', string='Admission')
    surgeries_id = fields.Many2one('surgeries', string='Surgery')
