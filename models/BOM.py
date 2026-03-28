from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MrpBomCustom(models.Model):
    _inherit = 'mrp.bom'
    _description = 'Smart Bill of Materials'

    revision = fields.Integer(string='Revision', default=1)
    approved_by = fields.Many2one('res.users', string='Approved By')
    approval_date = fields.Date(string='Approval Date')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('approved', 'Approved'),
        ('obsolete', 'Obsolete'),
    ], string='Status', default='draft', tracking=True)
    notes = fields.Html(string='Technical Notes')
    waste_percentage = fields.Float(
        string='Waste %',
        default=0.0,
        help='Expected material waste percentage',
    )
    cost_per_unit = fields.Float(
        string='Cost per Unit',
        compute='_compute_cost_per_unit',
        store=True,
    )

    @api.depends('bom_line_ids.product_id', 'bom_line_ids.product_qty',
                 'product_qty', 'waste_percentage')
    def _compute_cost_per_unit(self):
        for bom in self:
            total_cost = 0.0
            for line in bom.bom_line_ids:
                total_cost += line.product_id.standard_price * line.product_qty
            # Apply waste percentage
            total_cost = total_cost * (1 + bom.waste_percentage / 100)
            bom.cost_per_unit = total_cost / bom.product_qty if bom.product_qty else 0.0

    def action_approve(self):
        for bom in self:
            bom.write({
                'state': 'approved',
                'approved_by': self.env.user.id,
                'approval_date': fields.Date.today(),
            })

    def action_obsolete(self):
        for bom in self:
            bom.write({'state': 'obsolete'})

    def action_reset_draft(self):
        for bom in self:
            bom.write({'state': 'draft', 'revision': bom.revision + 1})

    @api.constrains('waste_percentage')
    def _check_waste_percentage(self):
        for bom in self:
            if bom.waste_percentage < 0 or bom.waste_percentage > 100:
                raise ValidationError(_('Waste percentage must be between 0 and 100.'))


class MrpBomLine(models.Model):
    _inherit = 'mrp.bom.line'

    is_critical = fields.Boolean(string='Critical Component', default=False)
    lead_time_days = fields.Integer(
        string='Lead Time (days)',
        related='product_id.seller_ids.delay',
        store=False,
    )
    substitution_product_id = fields.Many2one(
        'product.product',
        string='Substitute Product',
        help='Alternative product if primary is unavailable',
    )
    line_notes = fields.Char(string='Notes')