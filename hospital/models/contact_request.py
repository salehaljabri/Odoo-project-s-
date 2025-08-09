from odoo import models, fields

class ContactRequest(models.Model):
    _name = 'contact.request'
    _description = 'طلب من صفحة التواصل'

    name = fields.Char(string='الاسم')
    email = fields.Char(string='البريد الإلكتروني')
    phone = fields.Char(string='رقم الهاتف')
    subject = fields.Char(string='الموضوع')
    message = fields.Text(string='الرسالة')
    date = fields.Datetime(string='التاريخ', default=fields.Datetime.now,readonly=True)