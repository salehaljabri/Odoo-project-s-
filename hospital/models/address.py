from odoo import api, models, fields

class address(models.Model):
    _name = 'address'
    _description = 'address'
    neighborhood_id = fields.Many2one('neighborhood', string='Directorate')
    directorate_id = fields.Many2one(related='neighborhood_id.directorate_id', string='Directorate')
    address_governorate_id = fields.Many2one(related='directorate_id.governorate_id' , readonly=False,store=False)#___المحافظة
    address_code = fields.Char(
        string="code",
        compute="_address_code",
        store=True  # اختياري: لتخزين القيمة في قاعدة البيانات
        ,readonly=True

    )
    @api.depends('neighborhood_id.code', 'directorate_id.code','address_governorate_id.code')
    def _address_code(self):
        for record in self:
            if record.neighborhood_id:
                # حساب المجموع من الحقول في نموذج Patients
                record.address_code =(record.address_governorate_id.code if record.address_governorate_id.code else " ")+'\\'+(record.directorate_id.code if record.directorate_id.code else "")+'\\'+(record.neighborhood_id.code if record.neighborhood_id.code else "")
            else:
                record.address_code = ""
                