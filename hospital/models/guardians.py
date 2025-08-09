from odoo import models, fields, api
from ..encryption_utils import encrypt_data, decrypt_data


class Guardians(models.Model):
    _name = 'guardians'
    _description = 'Guardians'

    guardian_id = fields.Integer(string='Guardian ID')

    # --- الحقول المشفرة ---
    _name_encrypted = fields.Text(string="Encrypted Name", readonly=True)
    _phone_num_encrypted = fields.Text(string="Encrypted Phone Number", readonly=True)
    _address_encrypted = fields.Text(string="Encrypted Address", readonly=True)
    _directorate_encrypted = fields.Text(string="Encrypted Directorate", readonly=True)
    _governorate_encrypted = fields.Text(string="Encrypted Governorate", readonly=True)

    # --- الحقول القابلة للتحرير ---
    name = fields.Char(compute="_compute_name", inverse="_set_name", string="Name")
    phone_num = fields.Char(compute="_compute_phone_num", inverse="_set_phone_num", string="Phone Number")

    address_id = fields.Many2one(
        'neighborhood',
        compute="_compute_address",
        inverse="_set_address",
        string='Address'
    )

    address_directorate_id = fields.Many2one(
        'directorate',
        compute="_compute_directorate",
        store=False,
        readonly=True
    )

    address_governorate_id = fields.Many2one(
        'governorate',
        compute="_compute_governorate",
        store=False,
        readonly=True
    )

    relationship_id = fields.Many2one('relationship.type', string='Relationship')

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

    def _set_address(self):
        for record in self:
            if record.address_id:
                record._address_encrypted = encrypt_data(record.address_id.display_name)
                record._directorate_encrypted = encrypt_data(record.address_id.directorate_id.name)
                record._governorate_encrypted = encrypt_data(record.address_id.directorate_id.governorate_id.name)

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

    @api.depends('_address_encrypted')
    def _compute_address(self):
        from odoo.exceptions import ValidationError

        for record in self:
            try:
                decrypted_addr = decrypt_data(record._address_encrypted) if record._address_encrypted else ""
                if decrypted_addr:
                    addr_record = self.env['neighborhood'].search([('name', '=', decrypted_addr)], limit=1)
                    record.address_id = addr_record.id if addr_record else False
                else:
                    record.address_id = False
            except:
                record.address_id = False

    @api.depends('_directorate_encrypted')
    def _compute_directorate(self):
        for record in self:
            try:
                record.address_directorate_id = False
                if record._directorate_encrypted:
                    directorate_name = decrypt_data(record._directorate_encrypted)
                    directorate = self.env['directorate'].search([('name', '=', directorate_name)], limit=1)
                    record.address_directorate_id = directorate.id if directorate else False
            except:
                record.address_directorate_id = False

    @api.depends('_governorate_encrypted')
    def _compute_governorate(self):
        for record in self:
            try:
                record.address_governorate_id = False
                if record._governorate_encrypted:
                    governorate_name = decrypt_data(record._governorate_encrypted)
                    governorate = self.env['governorate'].search([('name', '=', governorate_name)], limit=1)
                    record.address_governorate_id = governorate.id if governorate else False
            except:
                record.address_governorate_id = False

    # ------------------------------------------------------
    # تعديل دالة read()
    # ------------------------------------------------------

    def read(self, fields=None, load='_classic_read'):
        records = super(Guardians, self).read(fields, load)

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
            if '_address_encrypted' in fields and 'address_id' in record:
                try:
                    encrypted_addr = record.get('_address_encrypted')
                    decrypted_addr = decrypt_data(encrypted_addr) if encrypted_addr else ""
                    if decrypted_addr:
                        addr = self.env['neighborhood'].search([('name', '=', decrypted_addr)], limit=1)
                        record['address_id'] = addr.id if addr else False
                    else:
                        record['address_id'] = False
                except:
                    record['address_id'] = False
            if '_directorate_encrypted' in fields and 'address_directorate_id' in record:
                try:
                    encrypted_dir = record.get('_directorate_encrypted')
                    decrypted_dir = decrypt_data(encrypted_dir) if encrypted_dir else ""
                    if decrypted_dir:
                        dir_rec = self.env['directorate'].search([('name', '=', decrypted_dir)], limit=1)
                        record['address_directorate_id'] = dir_rec.id if dir_rec else False
                    else:
                        record['address_directorate_id'] = False
                except:
                    record['address_directorate_id'] = False
            if '_governorate_encrypted' in fields and 'address_governorate_id' in record:
                try:
                    encrypted_gov = record.get('_governorate_encrypted')
                    decrypted_gov = decrypt_data(encrypted_gov) if encrypted_gov else ""
                    if decrypted_gov:
                        gov_rec = self.env['governorate'].search([('name', '=', decrypted_gov)], limit=1)
                        record['address_governorate_id'] = gov_rec.id if gov_rec else False
                    else:
                        record['address_governorate_id'] = False
                except:
                    record['address_governorate_id'] = False

        return records

    # ------------------------------------------------------
    # write و create
    # ------------------------------------------------------

    def write(self, vals):
        if 'name' in vals:
            vals['_name_encrypted'] = encrypt_data(vals['name'])
        if 'phone_num' in vals:
            vals['_phone_num_encrypted'] = encrypt_data(vals['phone_num'])
        if 'address_id' in vals:
            address = self.env['neighborhood'].browse(vals['address_id'])
            vals['_address_encrypted'] = encrypt_data(address.name) if address else ""
            vals['_directorate_encrypted'] = encrypt_data(address.directorate_id.name) if address and address.directorate_id else ""
            vals['_governorate_encrypted'] = encrypt_data(address.directorate_id.governorate_id.name) if address and address.directorate_id and address.directorate_id.governorate_id else ""

        return super(Guardians, self).write(vals)

    @api.model
    def create(self, vals):
        if 'name' in vals:
            vals['_name_encrypted'] = encrypt_data(vals['name'])
        if 'phone_num' in vals:
            vals['_phone_num_encrypted'] = encrypt_data(vals['phone_num'])
        if 'address_id' in vals:
            address = self.env['neighborhood'].browse(vals['address_id'])
            vals['_address_encrypted'] = encrypt_data(address.name) if address else ""
            vals['_directorate_encrypted'] = encrypt_data(address.directorate_id.name) if address and address.directorate_id else ""
            vals['_governorate_encrypted'] = encrypt_data(address.directorate_id.governorate_id.name) if address and address.directorate_id and address.directorate_id.governorate_id else ""

        return super(Guardians, self).create(vals)