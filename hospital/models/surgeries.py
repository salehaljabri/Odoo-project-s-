from odoo import api, models, fields

class Surgeries(models.Model):
    _name = 'surgeries'
    _description = 'Surgeries'
    _rec_name='name'

    surgeries_id = fields.Integer(string='Surgeries ID')
    name = fields.Char(string='Name')
    display_name = fields.Char(compute='_compute_display_name', inverse='_inverse_display_name', string='العمليات المعروض')
    admission=fields.Many2one('admissions.details')

    @api.depends('name')
    def _compute_display_name(self):
        for record in self:
            if self.env.user.has_group('base.group_user') and not self.env.user.has_group('base.group_erp_manager'):
                # ترميز التشخيص إذا كان مرتبطًا ببيانات القبول و المستخدم موظف
                record.display_name = '************'
            else:
                # عرض التشخيص الحقيقي في الحالات الأخرى
                record.display_name = record.name
    def _inverse_display_name(self):
        for record in self:
            # إذا تم تغيير القيمة في الحقل المعروض (display_name)، يتم تحديث الحقل الأصلي (name)
            if record.display_name != '************':
                record.name = record.display_name
