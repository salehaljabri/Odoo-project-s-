from odoo import models, fields,api
from odoo.exceptions import ValidationError

class Diagnoses_rel(models.Model):
    _name = 'diagnoses.rel'
    _description = 'Diagnoses_rel'

    admission_id=fields.Many2one('admissions.details')
    diagnoses_id=fields.Many2many('diagnoses')
    diagnoses_type_id=fields.Many2one('diagnoses.type')


