INDIGO - PRIVATE TICKET PORTAL

This package intentionally contains NO passenger ticket PDFs.

Run locally:
1. Install Python 3.10+
2. Open terminal in this folder
3. python -m venv .venv
4. Activate the environment (Windows PowerShell: .venv\Scripts\Activate.ps1)
5. pip install -r requirements.txt
6. python app.py
7. Open http://127.0.0.1:5000

Admin: http://127.0.0.1:5000/admin
Default username: admin
Default password: ChangeMe123!
Change these before public deployment using ADMIN_USER and ADMIN_PASSWORD environment variables.
Also set a strong SECRET_KEY. For public hosting, use persistent private storage for private_uploads and the SQLite database (or migrate to managed database/storage). Do not place ticket PDFs in a public/static folder.

Passenger lookup: PNR + registered mobile number. OTP is disabled as requested. Anyone who knows both details can access that ticket; use unique, non-shared phone numbers and protect admin credentials.

For Render or another host, configure the start command: gunicorn app:app
This package is deployment-ready source, not a live hosted website. A public URL requires deployment to a hosting account.
