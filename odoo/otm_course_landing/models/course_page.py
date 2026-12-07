import re
import secrets
from odoo import api, fields, models
from odoo.exceptions import ValidationError

ITEM_KINDS = [
    ('badge', 'Credibility Badge'),
    ('stat', 'Statistic'),
    ('route', 'Course Route Step'),
    ('exam_window', 'Exam Window'),
    ('salary', 'Salary Figure'),
    ('career', 'Career Option'),
    ('feature', 'Why Us / Feature'),
    ('eligibility', 'Eligibility'),
    ('skill', 'Skill'),
    ('employer', 'Employer / Recruiter Logo'),
    ('testimonial', 'Testimonial'),
    ('campus', 'Campus / Contact Branch'),
    ('fee', 'Fee Item'),
    ('benefit', 'Benefit'),
]
SLUG_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')


class OtmCoursePage(models.Model):
    _name = 'otm.course.page'
    _description = 'Course Landing Page'
    _order = 'sequence, id'

    name = fields.Char('Internal Name', required=True)
    slug = fields.Char('URL Slug', required=True, index=True,
                       help='Public path, e.g. cma-usa gives /cma-usa on the frontend.')
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    published = fields.Boolean(default=True)

    institution_name = fields.Char('Institution Name')
    institution_tagline = fields.Char('Institution Tagline')
    logo = fields.Image('Logo', max_width=512, max_height=512)
    course_title = fields.Char('Hero Title', required=True)
    tagline = fields.Char('Hero Tagline')
    subtitle = fields.Text('Hero Subtitle')
    hero_image = fields.Image('Hero Image', max_width=1600, max_height=1600)
    cta_label = fields.Char('CTA Button Label', default='Join Now')
    form_title = fields.Char('Lead Form Title', default='Get a Free Counselling Call')
    form_button = fields.Char('Lead Form Button', default='Request Callback')
    thank_you = fields.Char('Thank-you Message',
                            default='Thank you! Our counsellor will call you shortly.')

    primary_color = fields.Char('Primary Color', default='#0b3d91')
    accent_color = fields.Char('Accent Color', default='#f5a623')

    phone = fields.Char('Phone')
    whatsapp = fields.Char('WhatsApp Number', help='Digits with country code, e.g. 919876543210')
    email = fields.Char('Email')
    address = fields.Text('Address')
    website = fields.Char('Website')
    footer_note = fields.Char('Footer Note')

    meta_title = fields.Char('SEO Title')
    meta_description = fields.Char('SEO Description')
    meta_pixel_id = fields.Char('Meta Pixel ID')
    gtm_id = fields.Char('Google Tag Manager ID')
    ga_id = fields.Char('Google Analytics ID')

    item_ids = fields.One2many('otm.course.item', 'page_id', string='Content Blocks')
    syllabus_ids = fields.One2many('otm.course.syllabus', 'page_id', string='Syllabus Parts')
    faq_ids = fields.One2many('otm.course.faq', 'page_id', string='FAQ Entries')
    lead_ids = fields.One2many('otm.course.lead', 'page_id', string='Lead Records')
    lead_count = fields.Integer('Leads', compute='_compute_lead_count')

    _slug_uniq = models.Constraint('unique(slug)', 'The URL slug must be unique.')

    @api.depends('lead_ids')
    def _compute_lead_count(self):
        data = {g['page_id'][0]: g['__count'] for g in self.env['otm.course.lead'].formatted_read_group(
            [('page_id', 'in', self.ids)], ['page_id'], ['__count'])}
        for rec in self:
            rec.lead_count = data.get(rec.id, 0)

    @api.constrains('slug')
    def _check_slug(self):
        for rec in self:
            if not SLUG_RE.match(rec.slug or ''):
                raise ValidationError('Slug may contain only lowercase letters, digits and single hyphens.')

    @api.onchange('name')
    def _onchange_name_slug(self):
        if self.name and not self.slug:
            self.slug = re.sub(r'[^a-z0-9]+', '-', self.name.lower()).strip('-')

    def action_view_leads(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Leads',
            'res_model': 'otm.course.lead',
            'view_mode': 'list,form',
            'domain': [('page_id', '=', self.id)],
            'context': {'default_page_id': self.id},
        }

    # ------------------------------------------------------------------
    # public payload
    # ------------------------------------------------------------------
    def _img(self, kind, rec, field):
        if not rec[field]:
            return ''
        stamp = int(rec.write_date.timestamp()) if rec.write_date else 0
        return 'img/%s/%s/%s?v=%s' % (kind, rec.id, field, stamp)

    def _public_payload(self):
        self.ensure_one()
        items = {key: [] for key, _label in ITEM_KINDS}
        for it in self.item_ids.sorted(key=lambda r: (r.sequence, r.id)):
            items[it.kind].append({
                'title': it.title or '',
                'value': it.value or '',
                'description': it.description or '',
                'group': it.group_label or '',
                'icon': it.icon or '',
                'image': self._img('item', it, 'image'),
            })
        return {
            'page': {
                'slug': self.slug,
                'institution': self.institution_name or '',
                'institution_tagline': self.institution_tagline or '',
                'logo': self._img('page', self, 'logo'),
                'hero_image': self._img('page', self, 'hero_image'),
                'course_title': self.course_title or '',
                'tagline': self.tagline or '',
                'subtitle': self.subtitle or '',
                'cta_label': self.cta_label or 'Join Now',
                'form_title': self.form_title or '',
                'form_button': self.form_button or 'Submit',
                'thank_you': self.thank_you or 'Thank you!',
                'primary': self.primary_color or '#0b3d91',
                'accent': self.accent_color or '#f5a623',
                'phone': self.phone or '',
                'whatsapp': re.sub(r'\D', '', self.whatsapp or ''),
                'email': self.email or '',
                'address': self.address or '',
                'website': self.website or '',
                'footer_note': self.footer_note or '',
                'meta_title': self.meta_title or self.course_title or '',
                'meta_description': self.meta_description or self.subtitle or '',
                'pixel': self.meta_pixel_id or '',
                'gtm': self.gtm_id or '',
                'ga': self.ga_id or '',
            },
            'items': items,
            'syllabus': [{
                'title': s.title,
                'description': s.description or '',
                'topics': [t.strip() for t in (s.topics or '').splitlines() if t.strip()],
            } for s in self.syllabus_ids.sorted(key=lambda r: (r.sequence, r.id))],
            'faqs': [{'question': f.question, 'answer': f.answer or ''}
                     for f in self.faq_ids.sorted(key=lambda r: (r.sequence, r.id))],
        }

    # ------------------------------------------------------------------
    # sample data (idempotent, runs once on install)
    # ------------------------------------------------------------------
    @api.model
    def _seed_sample(self):
        icp = self.env['ir.config_parameter'].sudo()
        if not icp.get_param('otm_course_landing.public_key'):
            icp.set_param('otm_course_landing.public_key', secrets.token_urlsafe(24))
        if icp.get_param('otm_course_landing.seeded'):
            return
        icp.set_param('otm_course_landing.seeded', '1')
        if self.with_context(active_test=False).search_count([]):
            return

        def it(kind, seq, title='', value='', description='', group='', icon=''):
            return (0, 0, {'kind': kind, 'sequence': seq, 'title': title, 'value': value,
                           'description': description, 'group_label': group, 'icon': icon})

        part1 = ['External Financial Reporting Decisions', 'Planning, Budgeting and Forecasting',
                 'Performance Management', 'Cost Management', 'Internal Controls',
                 'Technology and Analytics']
        part2 = ['Financial Statement Analysis', 'Corporate Finance', 'Decision Analysis',
                 'Risk Management', 'Investment Decisions', 'Professional Ethics']
        self.create({
            'name': 'CMA USA (Sample)',
            'slug': 'cma-usa',
            'institution_name': 'Logic School of Management',
            'institution_tagline': 'Learn. Lead. Succeed.',
            'course_title': 'Certified Management Accountant (CMA USA)',
            'tagline': 'Inform. Inspire. Innovate.',
            'subtitle': 'A globally respected credential from the Institute of Management '
                        'Accountants (IMA) for finance and management accounting professionals.',
            'phone': '+91 00000 00000',
            'whatsapp': '910000000000',
            'email': 'info@example.com',
            'address': 'Edit address in Course Landing > Pages',
            'footer_note': 'Sample content. Edit everything from the Odoo backend.',
            'item_ids': [
                it('badge', 1, 'Since 1919', 'IMA'),
                it('badge', 2, 'Regulated by IMA', 'Institute of Management Accountants'),
                it('stat', 1, 'Qualified Professionals', '100,000+'),
                it('stat', 2, 'Students Trained', 'Edit me'),
                it('stat', 3, 'Countries', '140+'),
                it('stat', 4, 'Exam Parts', '2'),
                it('route', 1, 'Part 1', '5 months', 'Six sections, MCQ plus essay'),
                it('route', 2, 'Part 2', '5 months', 'Six sections, MCQ plus essay'),
                it('route', 3, 'Work Experience', '24 months', 'Management accounting or finance experience'),
                it('exam_window', 1, 'Window 1', 'Jan - Feb'),
                it('exam_window', 2, 'Window 2', 'May - Jun'),
                it('exam_window', 3, 'Window 3', 'Sep - Oct'),
                it('salary', 1, 'Starting', 'Edit me'),
                it('salary', 2, 'Median', 'Edit me'),
                it('salary', 3, 'Peak', 'Edit me'),
                it('career', 1, 'Internal Auditor', group='Corporate'),
                it('career', 2, 'Cost Accountant', group='Corporate'),
                it('career', 3, 'Financial Analyst', group='Corporate'),
                it('career', 4, 'Risk Management', group='Consultancy'),
                it('career', 5, 'Business Strategy', group='Consultancy'),
                it('feature', 1, 'Expert Faculty', description='Experienced, certified mentors.', icon='🎓'),
                it('feature', 2, 'Proven Results', description='Edit with your results.', icon='🏆'),
                it('feature', 3, 'Smart Pedagogy', description='Concept to exam-ready practice.', icon='💡'),
                it('eligibility', 1, 'Bachelor\'s degree',
                   description='From a recognised university (final-year students may register).'),
                it('eligibility', 2, '2 years experience',
                   description='In management accounting or finance, after passing both parts.'),
                it('skill', 1, 'Interpretation'), it('skill', 2, 'Application'),
                it('skill', 3, 'Writing'), it('skill', 4, 'Calculation'),
                it('fee', 1, 'Course Fee', 'Contact us', 'Edit amount and instalments'),
                it('campus', 1, 'Main Campus', '+91 00000 00000', 'Edit address'),
            ],
            'syllabus_ids': [
                (0, 0, {'sequence': 1, 'title': 'Part 1: Financial Planning, Performance and Analytics',
                        'topics': '\n'.join(part1)}),
                (0, 0, {'sequence': 2, 'title': 'Part 2: Strategic Financial Management',
                        'topics': '\n'.join(part2)}),
            ],
            'faq_ids': [
                (0, 0, {'sequence': 1, 'question': 'Who can take the CMA USA exam?',
                        'answer': 'Graduates and final-year students can register. Edit this answer.'}),
                (0, 0, {'sequence': 2, 'question': 'How long does it take to complete?',
                        'answer': 'Most candidates complete both parts in about a year.'}),
            ],
        })


class OtmCourseItem(models.Model):
    _name = 'otm.course.item'
    _description = 'Course Landing Content Block'
    _order = 'page_id, kind, sequence, id'

    page_id = fields.Many2one('otm.course.page', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    kind = fields.Selection(ITEM_KINDS, required=True, default='feature')
    title = fields.Char()
    value = fields.Char()
    description = fields.Text()
    group_label = fields.Char('Group')
    icon = fields.Char('Icon / Emoji')
    image = fields.Image(max_width=800, max_height=800)


class OtmCourseSyllabus(models.Model):
    _name = 'otm.course.syllabus'
    _description = 'Course Syllabus Part'
    _order = 'page_id, sequence, id'

    page_id = fields.Many2one('otm.course.page', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    title = fields.Char(required=True)
    description = fields.Text()
    topics = fields.Text(help='One topic per line.')


class OtmCourseFaq(models.Model):
    _name = 'otm.course.faq'
    _description = 'Course FAQ'
    _order = 'page_id, sequence, id'

    page_id = fields.Many2one('otm.course.page', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    question = fields.Char(required=True)
    answer = fields.Text()
