from odoo import api, models, fields
from ..encryption_utils import encrypt_data, decrypt_data


class Diagnoses(models.Model):
    _name = 'diagnoses'
    _description = 'Diagnoses'
    _rec_name = 'name'

    diagnoses_rel = fields.Many2many('diagnoses.rel')
    admission = fields.Many2one('admissions.details')

    # --- الحقول الجديدة ---
    _name_encrypted = fields.Text(string="Encrypted Diagnosis", readonly=True)

    # --- الحقول القابلة للعرض والتشفير ---
    name = fields.Text(
        compute="_decrypt_name",
        inverse="_encrypt_name",
        string='Content'
    )

    display_name = fields.Char(
        compute='_compute_display_name',
        inverse='_inverse_display_name',
        string='التشخيص المعروض'
    )

    # ------------------------------------------------------
    # عمليات التشفير (قبل الحفظ)
    # ------------------------------------------------------

    def _encrypt_name(self):
        for record in self:
            if record.name:
                record._name_encrypted = encrypt_data(record.name)

    # ------------------------------------------------------
    # عمليات فك التشفير (عند العرض)
    # ------------------------------------------------------

    @api.depends('_name_encrypted')
    def _decrypt_name(self):
        for record in self:
            try:
                record.name = decrypt_data(record._name_encrypted) if record._name_encrypted else ""
            except:
                record.name = "[فشل فك التشفير]"

    # ------------------------------------------------------
    # عرض الاسم المشفر أو النص المؤقت
    # ------------------------------------------------------

    @api.depends('_name_encrypted')
    def _compute_display_name(self):
        for record in self:
            if self.env.user.has_group('base.group_user') and not self.env.user.has_group('base.group_erp_manager'):
                record.display_name = '************'
            else:
                try:
                    decrypted = decrypt_data(record._name_encrypted) if record._name_encrypted else ""
                    record.display_name = decrypted or ""
                except:
                    record.display_name = "[غير قادر على فك التشفير]"

    def _inverse_display_name(self):
        for record in self:
            if record.display_name != '************':
                record.name = record.display_name

    # ------------------------------------------------------
    # write و create
    # ------------------------------------------------------

    @api.model
    def create(self, vals):
        if 'name' in vals:
            vals['_name_encrypted'] = encrypt_data(vals['name'])
        return super(Diagnoses, self).create(vals)

    def write(self, vals):
        if 'name' in vals:
            vals['_name_encrypted'] = encrypt_data(vals['name'])
        return super(Diagnoses, self).write(vals)

    # ------------------------------------------------------
    # read()
    # ------------------------------------------------------

    def read(self, fields=None, load='_classic_read'):
        records = super(Diagnoses, self).read(fields, load)

        if not fields:
            return records

        for record in records:
            if '_name_encrypted' in fields and 'name' in record:
                try:
                    encrypted = record.get('_name_encrypted')
                    record['name'] = decrypt_data(encrypted) if encrypted else ""
                except:
                    record['name'] = "[فشل فك التشفير]"
            if '_name_encrypted' in fields and 'display_name' in record:
                try:
                    encrypted = record.get('_name_encrypted')
                    decrypted = decrypt_data(encrypted) if encrypted else ""
                    if self.env.user.has_group('base.group_user') and not self.env.user.has_group('base.group_erp_manager'):
                        record['display_name'] = '************'
                    else:
                        record['display_name'] = decrypted or ""
                except:
                    record['display_name'] = "[غير قادر على فك التشفير]"

        return records