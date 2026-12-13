"""Create a deployable copy without committing a project-specific configuration."""
import argparse,json,shutil,re
from pathlib import Path
from urllib.parse import urlparse
R=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--config',type=Path,required=True);a.add_argument('--site-url',required=True);opt=a.parse_args()
c=json.loads(opt.config.read_text());required=['apiKey','authDomain','projectId','appId']
if not all(isinstance(c.get(k),str) and c[k] for k in required):raise SystemExit('Supply the Firebase web-app configuration JSON, not a service account.')
if not re.fullmatch(r'[a-z][a-z0-9-]{4,62}',c['projectId']):raise SystemExit('Invalid project ID.')
if any(k in c for k in ['private_key','client_email','refresh_token','type']):raise SystemExit('Do not supply service account credentials.')
parsed=urlparse(opt.site_url)
if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.path not in ('','/') or parsed.query or parsed.fragment:raise SystemExit('Use the HTTPS origin of your Hosting site.')
allowed=['apiKey','authDomain','projectId','appId','storageBucket','messagingSenderId','measurementId','databaseURL']
if any(k in c and not isinstance(c[k],str) for k in allowed):raise SystemExit('Invalid web config field.')
config=json.dumps({k:c[k] for k in allowed if k in c},ensure_ascii=True).replace('<','\\u003c')
site=parsed.netloc
dest=R/'build';dest.mkdir(exist_ok=True);shutil.copytree(R/'public',dest/'public',dirs_exist_ok=True)
for f in ['firebase.json','firestore.rules','firestore.indexes.json']:shutil.copy2(R/f,dest/f)
p=dest/'public/index.html';s=p.read_text().replace('window.REVIEWER_FIREBASE_CONFIG = null;','window.REVIEWER_FIREBASE_CONFIG = '+config+';').replace('REVIEWER_PROJECT_ID_PLACEHOLDER',c['projectId']).replace('reviewer.example',site);p.write_text(s)
print('Configured build/public. Review Firebase project and rules before deploying; do not commit build/.')
