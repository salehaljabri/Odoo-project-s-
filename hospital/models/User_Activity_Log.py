from odoo import models, fields

class UserActivityLog(models.Model):
    _name = 'user.activity.log'
    _description = 'سجل أنشطة المستخدمين'

    user_id = fields.Many2one('res.users', string='المستخدم', readonly=True)
    action = fields.Selection(
        selection=[
            ('create', 'إنشاء'),
            ('write', 'تعديل'),
            ('unlink', 'حذف'),
        ],
        string='الإجراء',
        readonly=True
    )
    record_id = fields.Many2one('admissions.details', string='السجل', readonly=True)
    date = fields.Datetime(string='التاريخ', default=fields.Datetime.now, readonly=True)
    details = fields.Text(string='التفاصيل', readonly=True)