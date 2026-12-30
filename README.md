# ClipPilot (FYP)

AI agent that makes one-minute videos from a prompt.
Sprint 1: GitHub, email and Google authentication, database, screen designs.

## 1. Supabase
1. Create a free project at supabase.com.
2. SQL Editor: paste `supabase/schema.sql` and run it.
3. Copy the Project URL and Publishable key (Project Settings, API keys).
4. Authentication > URL Configuration: set Site URL and Redirect URL to `http://localhost:8000`.
5. Authentication > Sign In / Providers: keep Email on with "Confirm email" enabled.

## 2. Verification emails
The built-in sender only delivers to your Supabase team members (about 2 per hour).
## Sprint 1 Status

- [x] FastAPI server running locally (`127.0.0.1:8000/docs`)
- [x] `GET /config` returns `200 OK`
- [x] `GET /api/me` protected (`401 Unauthorized` without valid token)
- [x] Supabase `profiles` table verified (duplicate `profiless` removed)
- [x] `.gitignore` verified (`.env` excluded)
- [ ] Google Sign-in end-to-end flow (frontend/token test pending)
- [ ] Code pushed to GitHub

## Design (Figma)
- [YT PILOT Figma Design](https://www.figma.com/design/lfRtuzoxThg2m0eXndNAg0/Untitled?node-id=0-1&t=o7yozyC74doRnqy2-1)
For other addresses, open Authentication > SMTP settings and use Gmail:
host `smtp.gmail.com`, port `465`, username = your Gmail, password = a Google App Password
(needs 2-Step Verification).

## 3. Google sign-in
1. console.cloud.google.com: create a project and set up the OAuth consent screen (External).
   While it is in Testing, add your testers' emails.
2. Credentials > Create OAuth client ID > Web application.
3. Authorized redirect URI: `https://YOUR-PROJECT.supabase.co/auth/v1/callback`
4. Paste the Client ID and Secret into Supabase > Providers > Google.

## 4. Run
    python -m venv .venv
    .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env        # Mac/Linux: cp .env.example .env
    # edit .env, then:
    uvicorn app.main:app --reload --port 8000

Open http://localhost:8000

## 5. Push to GitHub
Create an empty repository on github.com (no README), then:

    git init
    git add .
    git status                    # .env must NOT be listed
    git commit -m "Sprint 1: auth, database, UI"
    git branch -M main
    git remote add origin https://github.com/YOUR-USERNAME/fyp-video-agent.git
    git push -u origin main

## 6. Screens
Use `docs/figma-prompt.md`, move the result into Figma, and add the Figma link here.

## Demo checklist
- [ ] Email sign up sends a verification link
- [ ] Sign in fails before verification, works after
- [ ] Google sign-in works
- [ ] New users appear in Table Editor > profiles
- [ ] Code is on GitHub without `.env`
- [ ] Figma link added
