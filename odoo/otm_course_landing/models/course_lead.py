import logging
from odoo import api, fields, models

_logger = logging.getLogger(__name__)


class OtmCourseLead(models.Model):
    _name = 'otm.course.lead'
    _description = 'Course Landing Lead'
    _order = 'id desc'

    page_id = fields.Many2one('otm.course.page', required=True, ondelete='cascade', index=True)
    name = fields.Char(required=True)
    phone = fields.Char(required=True, index=True)
    email = fields.Char()
    place = fields.Char()
    qualification = fields.Char()
    message = fields.Text()
    source_ip = fields.Char(index=True)
    utm_source = fields.Char()
    utm_medium = fields.Char()
    utm_campaign = fields.Char()
    state = fields.Selection([('new', 'New'), ('contacted', 'Contacted'), ('closed', 'Closed')],
                             default='new', required=True, index=True)
    synced = fields.Boolean('Synced to CRM', default=False)
    sync_note = fields.Char()

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            rec._sync_to_custom_leads()
        return records

    def _sync_to_custom_leads(self):
        """Fail-soft push into custom_leads_19's leads.logic when installed."""
        self.ensure_one()
        if 'leads.logic' not in self.env:
            return
        Leads = self.env['leads.logic'].sudo()
        try:
            with self.env.cr.savepoint():
                vals = {}
                candidates = {
                    'name': self.name, 'phone': self.phone, 'mobile': self.phone,
                    'email': self.email or False,
                    'remarks': 'Landing page: %s. %s' % (self.page_id.name, self.message or ''),
                }
                for key, val in candidates.items():
                    if key in Leads._fields and val:
                        vals[key] = val
                src = Leads._fields.get('leads_source')
                if src and src.type == 'many2one':
                    Source = self.env[src.comodel_name].sudo()
                    rec = Source.search([('name', '=', 'Website')], limit=1) or Source.create({'name': 'Website'})
                    vals['leads_source'] = rec.id
                lead = Leads.create(vals)
                self.write({'synced': True, 'sync_note': 'leads.logic #%s' % lead.id})
        except Exception as exc:  # noqa: BLE001 - never block lead capture
            _logger.warning('Course lead sync skipped: %s', exc)
            self.write({'sync_note': str(exc)[:200]})
