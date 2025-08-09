from odoo import models, fields,api

class Directorate(models.Model):
    _name = 'directorate'
    _description = 'Directorate'

    governorate_id = fields.Many2one('governorate', string='Governorate')
    name = fields.Char(string='Name')
    code =fields.Char(readonly=True,default="new")

    @api.model
    def create(self, data_list):
        res=super(Directorate,self).create(data_list)
        if res.code=='new':
            res.code=self.env['ir.sequence'].next_by_code('directorate_seq')
        return res