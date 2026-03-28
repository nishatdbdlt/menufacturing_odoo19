from odoo import models, fields, api, _


class MrpWorkcenterCustom(models.Model):
    _inherit = 'mrp.workcenter'

    location = fields.Char(string='Physical Location')
    capacity = fields.Integer(string='Max Capacity (units/hr)', default=1)
    maintenance_last_date = fields.Date(string='Last Maintenance')
    maintenance_next_date = fields.Date(string='Next Maintenance')
    responsible_id = fields.Many2one('res.users', string='Responsible')
    machine_type = fields.Selection([
        ('cnc', 'CNC Machine'),
        ('lathe', 'Lathe'),
        ('press', 'Press'),
        ('assembly', 'Assembly'),
        ('welding', 'Welding'),
        ('packaging', 'Packaging'),
        ('other', 'Other'),
    ], string='Machine Type', default='other')
    oee_target = fields.Float(string='OEE Target (%)', default=85.0)
    current_oee = fields.Float(
        string='Current OEE (%)',
        compute='_compute_current_oee',
    )
    is_active_maintenance = fields.Boolean(string='Under Maintenance', default=False)

    def _compute_current_oee(self):
        for wc in self:
            # OEE = Availability × Performance × Quality (simplified)
            if wc.time_efficiency and wc.capacity:
                wc.current_oee = min(wc.time_efficiency, 100.0)
            else:
                wc.current_oee = 0.0

    def action_schedule_maintenance(self):
        self.ensure_one()
        return {
            'name': _('Schedule Maintenance'),
            'type': 'ir.actions.act_window',
            'res_model': 'mrp.workcenter',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
        }