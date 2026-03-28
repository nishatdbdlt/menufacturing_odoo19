# from odoo import models, fields, api


# class smart__manufacturin(models.Model):
#     _name = 'smart__manufacturin.smart__manufacturin'
#     _description = 'smart__manufacturin.smart__manufacturin'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

