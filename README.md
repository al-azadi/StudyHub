# StudyHub — Django learning community

A responsive Django community app inspired by StudyBud, extended with a Reddit-style feed, learning resources, project posts, study rooms, profiles, friend requests, direct messages, themes, optional location display, and a personal study-helper chat.

## Requirements
- Python 3.10+
- Windows 10/11, macOS or Linux
- SQLite by default (no database server or Docker required)

## Windows installation
Open PowerShell in this folder:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py makemigrations community
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/ . Admin: http://127.0.0.1:8000/admin/ .

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` then activate again.

## Optional MySQL
The default SQLite configuration is ready to run. To use MySQL, install a compatible MySQL client library for your Windows Python environment, copy `.env.example` to `.env`, set `DB_ENGINE=mysql`, and enter the database name, username, password, host and port. For the existing local MySQL setup, the documented host port is `3307`. Add `python-dotenv` loading in settings or export the environment variables in your terminal before starting Django. Create the database first, then run migrations.

## Included features
- User registration/login/logout and Django admin
- Community feed, search, post categories, topics, voting and comments
- Resource and project directories; file and image uploads
- User profiles, profile photo, bio, website and six visual themes
- Friend requests, acceptance and connection list
- One-to-one text messaging and study rooms
- Personal assistant conversation history (local demo response)
- Optional location label: users must opt in using `share_location`; no GPS is collected by this starter

## Important production work
This is a runnable development starter, not a hardened public deployment. Before launch: set a strong secret key, `DEBUG=False`, HTTPS and secure cookies; configure a production database, static/media storage, backups, rate limiting, email verification, moderation/reporting, malware scanning for uploads, and privacy/retention policies. Direct messages and room messages currently use standard Django form submissions (not WebSockets/live push). The included assistant is a clearly labelled local fallback; connect an AI provider and implement server-side API calls with secret keys stored only in environment variables for actual AI-generated replies. Location is a user-entered optional label, not live GPS sharing.


## Profile photos and live GPS
- Edit profile to upload/change your avatar.
- Enable `Share location` and save. Then open your own profile and allow location access in the browser.
- GPS updates are sent while your profile page remains open (browser geolocation requires localhost or HTTPS).
- Only accepted friends can see the shared map link. Your own profile shows your own GPS status.
- Disable `Share location` in profile settings to stop sharing and clear saved coordinates.
- GPS is opt-in; never enable it on a shared/public computer without considering privacy.

After updating the code, run `python manage.py makemigrations community` and `python manage.py migrate`.
