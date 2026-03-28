from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class MrpProductionOrder(models.Model):
    _inherit = 'mrp.production'
    _description = 'Smart Manufacturing Production Order'

    # Custom fields
    custom_ref = fields.Char(
        string='Custom Reference',
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
    )
    priority_level = fields.Selection([
        ('0', 'Normal'),
        ('1', 'High'),
        ('2', 'Critical'),
    ], string='Priority Level', default='0', tracking=True)

    department_id = fields.Many2one(
        'hr.department',
        string='Department',
        tracking=True,
    )
    supervisor_id = fields.Many2one(
        'res.users',
        string='Production Supervisor',
        tracking=True,
    )
    estimated_cost = fields.Float(
        string='Estimated Cost',
        compute='_compute_estimated_cost',
        store=True,
    )
    actual_cost = fields.Float(
        string='Actual Cost',
        compute='_compute_actual_cost',
        store=True,
    )
    quality_check_ids = fields.One2many(
        'mfg.quality.check',
        'production_id',
        string='Quality Checks',
    )
    quality_check_count = fields.Integer(
        string='Quality Checks',
        compute='_compute_quality_check_count',
    )
    rejection_reason = fields.Text(string='Rejection Reason')
    production_notes = fields.Text(string='Production Notes')

    scheduled_start = fields.Datetime(string='Scheduled Start')
    scheduled_end = fields.Datetime(string='Scheduled End')
    actual_start = fields.Datetime(string='Actual Start', readonly=True)
    actual_end = fields.Datetime(string='Actual End', readonly=True)

    efficiency_rate = fields.Float(
        string='Efficiency (%)',
        compute='_compute_efficiency_rate',
        store=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('custom_ref', _('New')) == _('New'):
                vals['custom_ref'] = self.env['ir.sequence'].next_by_code(
                    'mfg.production.order') or _('New')
        return super().create(vals_list)

    @api.depends('move_raw_ids.product_id', 'move_raw_ids.product_uom_qty')
    def _compute_estimated_cost(self):
        for rec in self:
            cost = 0.0
            for move in rec.move_raw_ids:
                cost += move.product_id.standard_price * move.product_uom_qty
            rec.estimated_cost = cost

    @api.depends('move_raw_ids.state', 'move_raw_ids.quantity')
    def _compute_actual_cost(self):
        for rec in self:
            cost = 0.0
            for move in rec.move_raw_ids:
                cost += move.product_id.standard_price * move.quantity
            rec.actual_cost = cost

    @api.depends('quality_check_ids')
    def _compute_quality_check_count(self):
        for rec in self:
            rec.quality_check_count = len(rec.quality_check_ids)

    @api.depends('scheduled_start', 'scheduled_end', 'actual_start', 'actual_end')
    def _compute_efficiency_rate(self):
        for rec in self:
            if rec.scheduled_start and rec.scheduled_end and rec.actual_start and rec.actual_end:
                planned_duration = (rec.scheduled_end - rec.scheduled_start).total_seconds()
                actual_duration = (rec.actual_end - rec.actual_start).total_seconds()
                if actual_duration > 0:
                    rec.efficiency_rate = (planned_duration / actual_duration) * 100
                else:
                    rec.efficiency_rate = 0.0
            else:
                rec.efficiency_rate = 0.0

    def action_start_production(self):
        self.ensure_one()
        if self.state not in ('confirmed', 'progress'):
            raise UserError(_('Production order must be confirmed to start.'))
        self.actual_start = fields.Datetime.now()
        self.write({'state': 'progress'})

    def action_end_production(self):
        self.ensure_one()
        self.actual_end = fields.Datetime.now()

    def action_view_quality_checks(self):
        self.ensure_one()
        return {
            'name': _('Quality Checks'),
            'type': 'ir.actions.act_window',
            'res_model': 'mfg.quality.check',
            'view_mode': 'list,form',
            'domain': [('production_id', '=', self.id)],
            'context': {'default_production_id': self.id},
        }

    @api.constrains('scheduled_start', 'scheduled_end')
    def _check_schedule_dates(self):
        for rec in self:
            if rec.scheduled_start and rec.scheduled_end:
                if rec.scheduled_end <= rec.scheduled_start:
                    raise ValidationError(
                        _('Scheduled end date must be after start date.'))