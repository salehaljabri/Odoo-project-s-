from odoo import models, fields

class TreatmentDepartment(models.Model):
    _name = 'treatment.department'
    _description = 'Treatment Department'

    treatment_department_id = fields.Integer(string='Treatment Department ID')
    name = fields.Char(string='Name')
