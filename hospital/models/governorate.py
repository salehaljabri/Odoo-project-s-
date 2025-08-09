from odoo import models, fields,api

class Governorate(models.Model):
    _name = 'governorate'
    _description = 'Governorate'

    name = fields.Char(string='Name')
    code =fields.Char(readonly=True,default="new")

    @api.model
    def create(self, data_list):
        res=super(Governorate,self).create(data_list)
        if res.code=='new':
            res.code=self.env['ir.sequence'].next_by_code('governorate_seq')
        return res
