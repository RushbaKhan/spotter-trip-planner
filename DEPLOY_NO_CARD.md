# Deploy WITHOUT Credit Card

Render & Railway often ask for a card. Use this instead:

| Part | Platform | Card needed? |
|------|----------|--------------|
| Backend (Django) | **PythonAnywhere** | No |
| Frontend (React) | **Vercel** | No |

---

## Part 1 — Backend on PythonAnywhere (FREE, no card)

### 1. Sign up
- Go to **https://www.pythonanywhere.com**
- Click **Pricing & signup** → **Create a Beginner account** (Free)
- No credit card required

### 2. Open a Bash console
- Dashboard → **Consoles** tab → **Bash** (start a new console)

### 3. Clone your code
```bash
git clone https://github.com/RushbaKhan/spotter-trip-planner.git
cd spotter-trip-planner/backend
```

### 4. Create virtualenv & install
```bash
mkvirtualenv --python=/usr/bin/python3.10 spotter
pip install -r requirements.txt
```

### 5. Set environment variables
```bash
echo 'export DJANGO_SECRET_KEY="change-this-to-any-random-string"' >> ~/.bashrc
echo 'export DEBUG="false"' >> ~/.bashrc
echo 'export DJANGO_ALLOWED_HOSTS="*"' >> ~/.bashrc
echo 'export CORS_ALLOW_ALL="true"' >> ~/.bashrc
source ~/.bashrc
```

### 6. Configure the Web app
- Go to **Web** tab → **Add a new web app**
- Choose **Manual configuration** → **Python 3.10**
- Click through until created

### 7. Edit WSGI file
- On the Web tab, click the **WSGI configuration file** link
- Delete everything and paste this (change `YOUR_USERNAME`):

```python
import os
import sys

path = '/home/YOUR_USERNAME/spotter-trip-planner/backend'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SECRET_KEY'] = 'change-this-to-any-random-string'
os.environ['DEBUG'] = 'false'
os.environ['DJANGO_ALLOWED_HOSTS'] = '*'
os.environ['CORS_ALLOW_ALL'] = 'true'
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spotter.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Replace `YOUR_USERNAME` with your PythonAnywhere username (top-right of dashboard).

### 8. Set virtualenv on Web tab
- Back on **Web** tab → **Virtualenv** section
- Enter: `/home/YOUR_USERNAME/.virtualenvs/spotter`

### 9. Reload
- Click the green **Reload** button on Web tab

### 10. Test backend
Open in browser:
```
https://YOUR_USERNAME.pythonanywhere.com/api/health/
```
Should show: `{"status":"ok"}`

Your backend URL is:
```
https://YOUR_USERNAME.pythonanywhere.com
```

---

## Part 2 — Frontend on Vercel (FREE, no card)

### 1. Sign up
- **https://vercel.com** → Sign up with GitHub

### 2. Import project
- **Add New → Project** → select `spotter-trip-planner`

### 3. Settings
| Setting | Value |
|---------|-------|
| Root Directory | `frontend` |
| Framework | Vite |

### 4. Environment variable
| Key | Value |
|-----|-------|
| `VITE_API_BASE_URL` | `https://YOUR_USERNAME.pythonanywhere.com` |

No trailing slash.

### 5. Deploy → open your Vercel URL → click **Plan Trip**

---

## Submit these 3 links

```
GitHub: https://github.com/RushbaKhan/spotter-trip-planner
Live:   https://your-app.vercel.app
Loom:   your video link
```

---

## Tips

- **PythonAnywhere free** = one web app, HTTPS included, sleeps after inactivity (first request may be slow)
- **Vercel** = fast frontend, no card for hobby projects
- If trip fails: check `VITE_API_BASE_URL` and test `/api/health/` first
- After changing Vercel env vars, click **Redeploy**

## Alternative (if PythonAnywhere feels hard)

Record your **Loom video running locally** (`npm run dev` + `python manage.py runserver`) and still submit GitHub + Loom. Having a live URL helps, but a working local demo in Loom is better than nothing — ask Spotter if live URL is mandatory if you truly cannot deploy.
