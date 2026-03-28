from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MfgQualityCheck(models.Model):
    _name = 'mfg.quality.check'
    _description = 'Manufacturing Quality Check'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Reference',
        required=True,
        copy=False,
        default=lambda self: _('New'),
    )
    production_id = fields.Many2one(
        'mrp.production',
        string='Production Order',
        required=True,
        ondelete='cascade',
    )
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        related='production_id.product_id',
        store=True,
    )
    inspector_id = fields.Many2one(
        'res.users',
        string='Inspector',
        default=lambda self: self.env.user,
    )
    check_date = fields.Datetime(
        string='Check Date',
        default=fields.Datetime.now,
    )
    state = fields.Selection([
        ('pending', 'Pending'),
        ('pass', 'Passed'),
        ('fail', 'Failed'),
        ('rework', 'Rework Required'),
    ], string='Result', default='pending', tracking=True)

    check_type = fields.Selection([
        ('visual', 'Visual Inspection'),
        ('dimensional', 'Dimensional Check'),
        ('functional', 'Functional Test'),
        ('material', 'Material Test'),
        ('final', 'Final Inspection'),
    ], string='Check Type', required=True, default='visual')

    qty_checked = fields.Float(string='Qty Checked', default=1.0)
    qty_passed = fields.Float(string='Qty Passed', default=0.0)
    qty_failed = fields.Float(string='Qty Failed', compute='_compute_qty_failed', store=True)

    notes = fields.Text(string='Observations')
    corrective_action = fields.Text(string='Corrective Action')

    line_ids = fields.One2many(
        'mfg.quality.check.line',
        'check_id',
        string='Check Parameters',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'mfg.quality.check') or _('New')
        return super().create(vals_list)

    @api.depends('qty_checked', 'qty_passed')
    def _compute_qty_failed(self):
        for rec in self:
            rec.qty_failed = max(rec.qty_checked - rec.qty_passed, 0.0)

    def action_pass(self):
        for rec in self:
            if not rec.qty_passed:
                raise ValidationError(_('Please enter the quantity passed.'))
            rec.write({'state': 'pass'})

    def action_fail(self):
        for rec in self:
            rec.write({'state': 'fail'})

    def action_rework(self):
        for rec in self:
            if not rec.corrective_action:
                raise ValidationError(_('Please specify the corrective action required.'))
            rec.write({'state': 'rework'})

    @api.constrains('qty_passed', 'qty_checked')
    def _check_qty(self):
        for rec in self:
            if rec.qty_passed > rec.qty_checked:
                raise ValidationError(_('Passed quantity cannot exceed checked quantity.'))


class MfgQualityCheckLine(models.Model):
    _name = 'mfg.quality.check.line'
    _description = 'Quality Check Parameter'

    check_id = fields.Many2one('mfg.quality.check', string='Quality Check', ondelete='cascade')
    parameter = fields.Char(string='Parameter', required=True)
    specification = fields.Char(string='Specification')
    actual_value = fields.Char(string='Actual Value')
    result = fields.Selection([
        ('pass', 'Pass'),
        ('fail', 'Fail'),
        ('na', 'N/A'),
    ], string='Result', default='na')
    notes = fields.Char(string='Notes')