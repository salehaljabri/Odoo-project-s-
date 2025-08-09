from odoo import models, fields

class Room(models.Model):
    _name = 'room'
    _description = 'Room'

    room_id = fields.Integer(string='Room ID')
    name = fields.Char(string='Name')
