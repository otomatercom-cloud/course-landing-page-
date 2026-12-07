# Course Landing (otm_course_landing + Next.js)

## 1. Odoo module (example: Logic server, service lg19; for elysians use service `elysians`)
```bash
# copy module
sudo cp -r odoo/otm_course_landing /opt/lg19/lg19-custom-addons/
sudo chown -R lg19:lg19 /opt/lg19/lg19-custom-addons/otm_course_landing
# stop service FIRST, install, then start
sudo service lg19 stop
sudo -u lg19 /opt/lg19/lg19-venv/bin/python3 /opt/lg19/odoo/odoo-bin -c /etc/lg19.conf -d lgdb_19 -i otm_course_landing --stop-after-init
sudo service lg19 start
# later updates: same command with -u instead of -i
```
For the elysians instance: `sudo service elysians stop` ... `-c /etc/elysians.conf -d demo` ... `sudo service elysians start`.

Read the API key (generated on install):
```bash
sudo -u postgres psql lgdb_19 -Atc "select value from ir_config_parameter where key='otm_course_landing.public_key'"
```

## 2. Next.js frontend
```bash
sudo mkdir -p /opt/course-landing && sudo cp -r frontend/. /opt/course-landing/ && cd /opt/course-landing
cp .env.example .env.local     # set ODOO_BASE_URL, ODOO_PUBLIC_KEY, DEFAULT_SLUG
npm install && npm run build
pm2 start npm --name course-landing -- start && pm2 save
# after env changes: pm2 restart course-landing --update-env
```
Point nginx (e.g. cma.yourdomain.in) to http://127.0.0.1:3010 and enable HTTPS.
Odoo must resolve its database without a login (single db or `dbfilter` set in the conf).

## 3. Use
Odoo > Course Landing > Landing Pages > New. Slug `cma-usa` opens `/cma-usa`.
Add every section as Content Blocks (kind column), Syllabus and FAQ lines. Empty sections are hidden automatically.
Page content refreshes within 60 seconds. Leads appear in Course Landing > Leads and sync to leads.logic when custom_leads_19 is installed.
