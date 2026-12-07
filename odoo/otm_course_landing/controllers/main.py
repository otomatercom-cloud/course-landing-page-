import base64
import hmac
import json
import logging
import re
from datetime import timedelta

from werkzeug.exceptions import NotFound

from odoo import fields, http
from odoo.http import request

_logger = logging.getLogger(__name__)
PARAM_KEY = 'otm_course_landing.public_key'


def _mimetype(raw):
    if raw[:3] == b'\xff\xd8\xff':
        return 'image/jpeg'
    if raw[:8] == b'\x89PNG\r\n\x1a\n':
        return 'image/png'
    if raw[:4] == b'RIFF' and raw[8:12] == b'WEBP':
        return 'image/webp'
    if raw[:3] == b'GIF':
        return 'image/gif'
    if b'<svg' in raw[:512].lower():
        return 'image/svg+xml'
    return 'application/octet-stream'


class OtmCourseLandingController(http.Controller):

    def _key_ok(self):
        key = request.env['ir.config_parameter'].sudo().get_param(PARAM_KEY)
        if not key:
            return True
        sent = request.httprequest.headers.get('X-Otm-Key', '')
        return hmac.compare_digest(str(key), str(sent))

    def _json(self, data, status=200):
        return request.make_json_response(data, status=status)

    def _page(self, slug):
        return request.env['otm.course.page'].sudo().search(
            [('slug', '=', slug), ('published', '=', True)], limit=1)

    @http.route('/otm_course/api/page/<string:slug>', type='http', auth='public',
                methods=['GET'], csrf=False)
    def page(self, slug, **kw):
        if not self._key_ok():
            return self._json({'ok': False, 'error': 'forbidden'}, 403)
        page = self._page(slug)
        if not page:
            return self._json({'ok': False, 'error': 'not_found'}, 404)
        return self._json({'ok': True, 'data': page._public_payload()})

    @http.route('/otm_course/img/<string:kind>/<int:rid>/<string:field>', type='http',
                auth='public', methods=['GET'], csrf=False)
    def image(self, kind, rid, field, **kw):
        env = request.env
        rec = env['otm.course.page'].sudo().browse()
        if kind == 'page' and field in ('logo', 'hero_image'):
            rec = env['otm.course.page'].sudo().search(
                [('id', '=', rid), ('published', '=', True)], limit=1)
        elif kind == 'item' and field == 'image':
            rec = env['otm.course.item'].sudo().search(
                [('id', '=', rid), ('page_id.published', '=', True)], limit=1)
        if not rec or not rec[field]:
            raise NotFound()
        raw = base64.b64decode(rec[field])
        return request.make_response(raw, headers=[
            ('Content-Type', _mimetype(raw)),
            ('Content-Length', str(len(raw))),
            ('Cache-Control', 'public, max-age=3600'),
        ])

    @http.route('/otm_course/api/lead/<string:slug>', type='http', auth='public',
                methods=['POST'], csrf=False)
    def lead(self, slug, **kw):
        if not self._key_ok():
            return self._json({'ok': False, 'error': 'forbidden'}, 403)
        try:
            data = json.loads(request.httprequest.get_data(as_text=True) or '{}')
        except ValueError:
            return self._json({'ok': False, 'error': 'bad_json'}, 400)
        if not isinstance(data, dict):
            return self._json({'ok': False, 'error': 'bad_json'}, 400)
        # honeypot and minimum fill time: pretend success to bots
        try:
            elapsed = int(data.get('elapsed_ms') or 0)
        except (TypeError, ValueError):
            elapsed = 0
        if data.get('hp') or elapsed < 2500:
            return self._json({'ok': True})
        try:
            page = self._page(slug)
            if not page:
                return self._json({'ok': False, 'error': 'not_found'}, 404)
            name = str(data.get('name') or '').strip()[:120]
            phone = re.sub(r'[^\d+]', '', str(data.get('phone') or ''))[:20]
            if not name or len(re.sub(r'\D', '', phone)) < 8:
                return self._json({'ok': False, 'error': 'invalid',
                                   'message': 'Please enter a valid name and phone number.'}, 400)
            ip = str(data.get('ip') or request.httprequest.remote_addr or '')[:64]
            Lead = request.env['otm.course.lead'].sudo()
            now = fields.Datetime.now()
            if Lead.search_count([('source_ip', '=', ip),
                                  ('create_date', '>=', now - timedelta(hours=1))]) >= 6:
                return self._json({'ok': False, 'error': 'rate_limited',
                                   'message': 'Too many requests. Please try later.'}, 429)
            dup = Lead.search([('page_id', '=', page.id), ('phone', '=', phone),
                               ('create_date', '>=', now - timedelta(hours=24))], limit=1)
            if not dup:
                def clean(key, size=200):
                    return str(data.get(key) or '').strip()[:size] or False
                Lead.create({
                    'page_id': page.id, 'name': name, 'phone': phone,
                    'email': clean('email', 120), 'place': clean('place', 120),
                    'qualification': clean('qualification', 120),
                    'message': clean('message', 1000), 'source_ip': ip,
                    'utm_source': clean('utm_source', 120), 'utm_medium': clean('utm_medium', 120),
                    'utm_campaign': clean('utm_campaign', 120),
                })
            return self._json({'ok': True})
        except Exception:  # noqa: BLE001
            request.env.cr.rollback()
            _logger.exception('Course landing lead failed')
            return self._json({'ok': False, 'error': 'server'}, 500)
