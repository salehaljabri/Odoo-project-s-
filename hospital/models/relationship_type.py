from odoo import models, fields

class RelationshipType(models.Model):
    _name = 'relationship.type'
    _description = 'Relationship Type'

    relationship_id = fields.Integer(string='Relationship ID')
    name = fields.Selection(selection=[('والد', 'والد'), ('زوج', 'زوج'), ('أخ', 'أخ'), ('ابن', 'ابن'),('جد', 'جد'), ('عم', 'عم'), ('خال', 'خال'), ('لا يوجد علاقة قرابة', 'لا يوجد علاقة قرابة')])