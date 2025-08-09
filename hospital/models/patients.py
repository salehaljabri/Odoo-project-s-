from odoo import models, fields, api
from ..encryption_utils import encrypt_data, decrypt_data


class Patients(models.Model):
    _name = 'patients'
    _description = 'Patients'

    patient_id = fields.Integer(string='Patient ID')

    # --- الحقول المشفرة ---
    _name_encrypted = fields.Text(string="Encrypted Name", readonly=True)
    _phone_num_encrypted = fields.Text(string="Encrypted Phone Number", readonly=True)
    _date_of_birth_encrypted = fields.Text(string="Encrypted Date of Birth", readonly=True)
    _nationality_encrypted = fields.Text(string="Encrypted Nationality", readonly=True)  # جديد

    # --- الحقول القابلة للتحرير ---
    name = fields.Char(compute="_compute_name", inverse="_set_name", string="Name")
    phone_num = fields.Char(compute="_compute_phone_num", inverse="_set_phone_num", string="Phone Number")
    date_of_birth = fields.Date(compute="_compute_date_of_birth", inverse="_set_date_of_birth", string="Date of Birth")
    
    nationality_id = fields.Many2one(
        'nationality',
        compute="_compute_nationality",
        inverse="_set_nationality",
        string="Nationality"
    )

    gender_id = fields.Selection([("ذكر", "ذكر"), ("انثى", "انثى")])
    admissions_ids = fields.One2many("admissions.details", "patient_id")

    # ------------------------------------------------------
    # عمليات التشفير (قبل الحفظ)
    # ------------------------------------------------------

    def _set_name(self):
        for record in self:
            if record.name:
                record._name_encrypted = encrypt_data(record.name)

    def _set_phone_num(self):
        for record in self:
            if record.phone_num:
                record._phone_num_encrypted = encrypt_data(record.phone_num)

    def _set_date_of_birth(self):
        for record in self:
            dob_str = str(record.date_of_birth) if record.date_of_birth else ""
            record._date_of_birth_encrypted = encrypt_data(dob_str)

    def _set_nationality(self):
        for record in self:
            if record.nationality_id:
                record._nationality_encrypted = encrypt_data(record.nationality_id.display_name)

    # ------------------------------------------------------
    # عمليات فك التشفير (عند العرض)
    # ------------------------------------------------------

    @api.depends('_name_encrypted')
    def _compute_name(self):
        for record in self:
            try:
                record.name = decrypt_data(record._name_encrypted) if record._name_encrypted else ""
            except:
                record.name = "[فشل فك التشفير]"

    @api.depends('_phone_num_encrypted')
    def _compute_phone_num(self):
        for record in self:
            try:
                record.phone_num = decrypt_data(record._phone_num_encrypted) if record._phone_num_encrypted else ""
            except:
                record.phone_num = "[فشل فك التشفير]"

    @api.depends('_date_of_birth_encrypted')
    def _compute_date_of_birth(self):
        from datetime import datetime
        for record in self:
            try:
                dob_str = decrypt_data(record._date_of_birth_encrypted) if record._date_of_birth_encrypted else ""
                record.date_of_birth = datetime.strptime(dob_str, "%Y-%m-%d").date() if dob_str else False
            except:
                record.date_of_birth = False

    @api.depends('_nationality_encrypted')
    def _compute_nationality(self):
        from odoo.exceptions import ValidationError

        for record in self:
            try:
                decrypted_nat = decrypt_data(record._nationality_encrypted) if record._nationality_encrypted else ""
                if decrypted_nat:
                    # مثال: البحث عن سجل الجنسية بناءً على اسمه المشفر
                    nat_record = self.env['nationality'].search([('name', '=', decrypted_nat)], limit=1)
                    record.nationality_id = nat_record.id if nat_record else False
                else:
                    record.nationality_id = False
            except:
                record.nationality_id = False

    # ------------------------------------------------------
    # تعديل دالة read()
    # ------------------------------------------------------

    def read(self, fields=None, load='_classic_read'):
        records = super(Patients, self).read(fields, load)

        if not fields:
            return records

        for record in records:
            if '_name_encrypted' in fields and 'name' in record:
                try:
                    record['name'] = decrypt_data(record.get('_name_encrypted')) or ""
                except:
                    record['name'] = "[غير قادر على فك التشفير]"
            if '_phone_num_encrypted' in fields and 'phone_num' in record:
                try:
                    record['phone_num'] = decrypt_data(record.get('_phone_num_encrypted')) or ""
                except:
                    record['phone_num'] = "[غير قادر على فك التشفير]"
            if '_date_of_birth_encrypted' in fields and 'date_of_birth' in record:
                try:
                    encrypted_dob = record.get('_date_of_birth_encrypted')
                    dob_str = decrypt_data(encrypted_dob) if encrypted_dob else ""
                    record['date_of_birth'] = dob_str
                except:
                    record['date_of_birth'] = ""
            if '_nationality_encrypted' in fields and 'nationality_id' in record:
                try:
                    encrypted_nat = record.get('_nationality_encrypted')
                    decrypted_nat = decrypt_data(encrypted_nat) if encrypted_nat else ""
                    if decrypted_nat:
                        nat_record = self.env['nationality'].search([('name', '=', decrypted_nat)], limit=1)
                        record['nationality_id'] = nat_record.id if nat_record else False
                    else:
                        record['nationality_id'] = False
                except:
                    record['nationality_id'] = False

        return records

    # ------------------------------------------------------
    # write و create
    # ------------------------------------------------------

    def write(self, vals):
        if 'name' in vals:
            vals['_name_encrypted'] = encrypt_data(vals['name'])
        if 'phone_num' in vals:
            vals['_phone_num_encrypted'] = encrypt_data(vals['phone_num'])
        if 'date_of_birth' in vals:
            dob_str = str(vals['date_of_birth']) if vals['date_of_birth'] else ""
            vals['_date_of_birth_encrypted'] = encrypt_data(dob_str)
        if 'nationality_id' in vals:
            nationality = self.env['nationality'].browse(vals['nationality_id'])
            vals['_nationality_encrypted'] = encrypt_data(nationality.name) if nationality else ""

        return super(Patients, self).write(vals)

    @api.model
    def create(self, vals):
        if 'name' in vals:
            vals['_name_encrypted'] = encrypt_data(vals['name'])
        if 'phone_num' in vals:
            vals['_phone_num_encrypted'] = encrypt_data(vals['phone_num'])
        if 'date_of_birth' in vals:
            dob_str = str(vals['date_of_birth']) if vals['date_of_birth'] else ""
            vals['_date_of_birth_encrypted'] = encrypt_data(dob_str)
        if 'nationality_id' in vals:
            nationality = self.env['nationality'].browse(vals['nationality_id'])
            vals['_nationality_encrypted'] = encrypt_data(nationality.name) if nationality else ""

        return super(Patients, self).create(vals)