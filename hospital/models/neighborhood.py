from odoo import models, fields,api

class Neighborhood(models.Model):
    _name = 'neighborhood'
    _description = 'Neighborhood'

    directorate_id = fields.Many2one('directorate', string='Directorate')
    name = fields.Char(string='Name')
    code =fields.Char(readonly=True,default="new")
    address_governorate_id = fields.Many2one(related='directorate_id.governorate_id' , readonly=False,store=False)#___المحافظة
    address_code = fields.Char(
        string="code",
        compute="_code",
        store=True  # اختياري: لتخزين القيمة في قاعدة البيانات
        ,readonly=True

    )
    @api.depends('code', 'directorate_id.code','address_governorate_id.code','name')
    def _code(self):
        for record in self:
            if record.name:
                # حساب المجموع من الحقول في نموذج Patients
                record.address_code =(record.address_governorate_id.code if record.address_governorate_id.code else " ")+'\\'+(record.directorate_id.code if record.directorate_id.code else "")+'\\'+(record.code if record.code else "")
            else:
                record.address_code = ""
    
    @api.model
    def create(self, data_list):
        res=super(Neighborhood,self).create(data_list)
        if res.code=='new':
            res.code=self.env['ir.sequence'].next_by_code('neighborhood_seq')
        return res